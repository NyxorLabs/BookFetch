"""Bounded metadata operations; independent of the book download transport."""
import concurrent.futures
import contextvars
import email.utils
import http.client
import ipaddress
import json
import logging
import math
import random
import secrets
import socket
import ssl
import threading
import time
from contextlib import contextmanager

from server import engine, opds_cache, opds_progress, opds_guard

DEFAULT_ATTEMPTS = 2
MAX_ATTEMPTS = 100
MAX_ATTEMPT_TIMEOUT = 300
MAX_RETRY_DELAY = 10
BUDGET = 60
COVER_BUDGET = 30
DNS_TIMEOUT = 5
TCP_TIMEOUT = 10
TLS_TIMEOUT = 20
HEADERS_TIMEOUT = 30
BODY_IDLE_TIMEOUT = 15
MAX_FEED = 2 * 1024 * 1024
LOG = logging.getLogger(__name__)
_POOL = concurrent.futures.ThreadPoolExecutor(max_workers=8, thread_name_prefix="opds")
_DNS = concurrent.futures.ThreadPoolExecutor(max_workers=8, thread_name_prefix="opds-dns")
_DNS_SLOTS = threading.BoundedSemaphore(8)
_LOCK = threading.Lock()
_ACTIVE = {}
_COOLDOWN = {}
_CURRENT = contextvars.ContextVar("opds_operation", default=None)
TRANSIENT = frozenset(("dns_temporary","connect_timeout","connection_failed","tls_timeout",
                       "catalog_response_timeout","catalog_read_timeout","catalog_network_error",
                       "catalog_http_500","catalog_http_502","catalog_http_503","catalog_http_504"))


class Error(engine.ProviderError):
    def __init__(self, code, phase=None, upstream_status=None, retry_after=None):
        super().__init__(code)
        self.phase = phase
        self.upstream_status = upstream_status
        self.retry_after = retry_after
        self.request_id = None


class Operation:
    def __init__(self, host, kind="metadata", max_attempts=DEFAULT_ATTEMPTS, attempt_timeout=BUDGET, refresh=False):
        self.host = host
        if type(attempt_timeout) is not int or not 1<=attempt_timeout<=MAX_ATTEMPT_TIMEOUT:
            raise ValueError("Invalid OPDS attempt timeout")
        self.attempt_timeout = COVER_BUDGET if kind=="cover" else attempt_timeout
        self.deadline = time.monotonic() + self.attempt_timeout
        self.refresh = refresh
        self.share_until = 0
        self.phase = "admission"
        if type(max_attempts) is not int or not 1<=max_attempts<=MAX_ATTEMPTS:
            raise ValueError("Invalid OPDS attempt limit")
        self.max_attempts = 1 if kind=="cover" else max_attempts
        self.retries = self.max_attempts - 1
        self.retry_count = 0
        self.request_id = secrets.token_hex(8)
        self.cancelled = threading.Event()
        self.user_cancel = opds_progress.cancel_event()
        self.socket_lock = threading.Lock()
        self.active_socket = None
        self.total_deadline = time.monotonic() + self.max_attempts*self.attempt_timeout + self.retries*MAX_RETRY_DELAY

    def check_cancel(self):
        if self.user_cancel is not None and self.user_cancel.is_set():
            raise Error("catalog_cancelled", self.phase)
        if self.cancelled.is_set():
            raise Error("catalog_deadline", self.phase)

    def remaining(self):
        self.check_cancel()
        left = min(self.deadline,self.total_deadline) - time.monotonic()
        if left <= 0:
            raise Error("catalog_deadline", self.phase)
        return left

    def bind_socket(self,sock):
        with self.socket_lock:
            self.check_cancel()
            self.active_socket=sock

    def clear_socket(self):
        with self.socket_lock:
            self.active_socket=None

    def abort(self):
        self.cancelled.set()
        with self.socket_lock:
            if self.active_socket is not None:
                try:
                    self.active_socket.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

    def wait_retry(self,delay):
        if self.user_cancel is None:
            time.sleep(delay)
        else:
            self.user_cancel.wait(delay)
        self.check_cancel()

    def next_attempt(self):
        self.check_cancel()
        self.retry_count += 1
        self.deadline=min(self.total_deadline,time.monotonic()+self.attempt_timeout)

    def timeout(self, phase, limit):
        self.phase = phase
        opds_progress.update(phase=phase)
        return min(limit, self.remaining())


def retry_seconds(value, now=None):
    if not isinstance(value, str) or len(value) > 128:
        return None
    if value.isascii() and value.isdecimal():
        return int(value)
    try:
        date = email.utils.parsedate_to_datetime(value)
        if date.tzinfo is None:
            return None
        return max(0, math.ceil(date.timestamp() - (time.time() if now is None else now)))
    except (ValueError, TypeError, OverflowError):
        return None


def pause_origin(host, seconds):
    with _LOCK:
        now = time.monotonic()
        for key in list(_COOLDOWN):
            if _COOLDOWN[key] <= now:
                del _COOLDOWN[key]
        # Never evict an active cooldown to make space. Fail closed if saturated.
        if len(_COOLDOWN) >= 256 and host not in _COOLDOWN:
            _COOLDOWN["*"] = max(_COOLDOWN.get("*", 0), now + seconds)
        else:
            _COOLDOWN[host] = max(_COOLDOWN.get(host, 0), now + seconds)


def check_pause(host):
    with _LOCK:
        seconds = math.ceil(max(_COOLDOWN.get(host, 0), _COOLDOWN.get("*", 0)) - time.monotonic())
    if seconds > 0:
        raise Error("catalog_cooldown", "admission", retry_after=seconds)


def acquire(host, kind):
    with _LOCK:
        key = (host, kind)
        if sum(_ACTIVE.values()) >= 8 or _ACTIVE.get(key, 0) >= (2 if kind == "metadata" else 1):
            raise Error("catalog_busy", "admission")
        _ACTIVE[key] = _ACTIVE.get(key, 0) + 1
    return key


def release(key):
    with _LOCK:
        _ACTIVE[key] -= 1
        if not _ACTIVE[key]:
            del _ACTIVE[key]


def run(host, work, kind="metadata", *, max_attempts=DEFAULT_ATTEMPTS, attempt_timeout=BUDGET, refresh=False):
    """Bound the caller even when the OS resolver is stalled. Slots remain held
    until worker exit; a timed-out request cannot start another outbound GET."""
    if _CURRENT.get() is not None:
        return work()
    op = Operation(host,kind,max_attempts,attempt_timeout,refresh)
    opds_progress.update(max_attempts=op.max_attempts,attempt_timeout=op.attempt_timeout)
    key = acquire(host,kind)
    context = contextvars.copy_context()

    def worker():
        token = _CURRENT.set(op)
        try:
            op.remaining()
            result=work()
            op.check_cancel()
            return result
        finally:
            _CURRENT.reset(token)
            release(key)

    try:
        future = _POOL.submit(context.run,worker)
    except BaseException:
        release(key)
        raise
    try:
        while True:
            op.check_cancel()
            left=op.total_deadline-time.monotonic()
            if left<=0:
                raise Error("catalog_deadline",op.phase)
            if concurrent.futures.wait((future,),timeout=min(.2,left)).done:
                return future.result()
    except Error as error:
        if str(error) in ("catalog_deadline","catalog_cancelled"):
            op.abort()
        error.request_id=op.request_id
        raise


def resolve(host, op):
    timeout = op.timeout("dns", DNS_TIMEOUT)
    if not _DNS_SLOTS.acquire(blocking=False):
        raise Error("catalog_busy", "dns")
    try:
        future = _DNS.submit(socket.getaddrinfo, host, 443, 0, socket.SOCK_STREAM)
    except BaseException:
        _DNS_SLOTS.release()
        raise
    future.add_done_callback(lambda _: _DNS_SLOTS.release())
    try:
        end=time.monotonic()+timeout
        while True:
            op.check_cancel()
            left=end-time.monotonic()
            if left<=0:
                raise Error("dns_temporary","dns")
            if concurrent.futures.wait((future,),timeout=min(.2,left)).done:
                addresses=future.result()
                break
    except socket.gaierror as error:
        raise Error("dns_temporary" if error.errno == socket.EAI_AGAIN else "dns_failed", "dns") from None
    # Same fail-closed public-address policy as engine.PinnedHTTPS.
    if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global or
                            ipaddress.ip_address(a[4][0]).is_multicast for a in addresses):
        raise Error("non_public_address", "dns")
    op.remaining()
    return addresses


@contextmanager
def phase_socket(sock, op, phase, limit):
    """Absolute per-phase cap, even for trickling HTTP headers/body."""
    timeout = op.timeout(phase, limit)
    expired = threading.Event()

    def interrupt():
        expired.set()
        try:
            sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

    sock.settimeout(timeout)
    timer = threading.Timer(timeout, interrupt)
    timer.daemon = True
    timer.start()
    try:
        yield
    except Exception:
        if expired.is_set():
            raise Error("catalog_deadline" if time.monotonic() >= op.deadline else
                        {"headers":"catalog_response_timeout","body":"catalog_read_timeout"}[phase], phase) from None
        raise
    finally:
        timer.cancel()
    if expired.is_set():
        raise Error({"headers":"catalog_response_timeout","body":"catalog_read_timeout"}[phase], phase)
    op.remaining()


def connect(host, op):
    addresses = resolve(host, op)
    last = Error("connection_failed", "tcp")
    tcp_deadline = time.monotonic() + TCP_TIMEOUT
    for family, kind, proto, _, address in addresses:
        op.phase = "tcp"
        opds_progress.update(phase="tcp")
        left = min(op.remaining(), tcp_deadline - time.monotonic())
        if left <= 0:
            raise last
        raw = socket.socket(family, kind, proto)
        tls = None
        connected = False
        try:
            op.bind_socket(raw)
            raw.settimeout(left)
            raw.connect(address)
            op.phase = "tls"
            context = ssl.create_default_context()
            raw.settimeout(op.timeout("tls", TLS_TIMEOUT))
            tls = context.wrap_socket(raw, server_hostname=host,do_handshake_on_connect=False)
            op.bind_socket(tls)
            tls.settimeout(op.timeout("tls", TLS_TIMEOUT))
            tls.do_handshake()
            op.remaining()
            connected = True
            return tls
        except ssl.SSLCertVerificationError:
            raise Error("tls_verify_failed", "tls") from None
        except ssl.SSLError:
            raise Error("tls_failed", "tls") from None
        except TimeoutError:
            if op.phase == "tls":
                raise Error("tls_timeout", "tls") from None
            last = Error("connect_timeout", "tcp")
        except OSError:
            if op.phase == "tls":
                raise Error("tls_failed", "tls") from None
            last = Error("connection_failed", "tcp")
        finally:
            if not connected:
                op.clear_socket()
                if tls is not None:
                    tls.close()
                raw.close()
    raise last


def response_data(url, auth=None, *, image=False, cache_cap=0):
    from server import opds
    u = opds.catalog_url(url)
    op = _CURRENT.get()
    if op is None:
        return run(u.hostname, lambda: response_data(url,auth,image=image,cache_cap=cache_cap),"cover" if image else "metadata")
    if u.hostname != op.host:
        raise Error("invalid_catalog_url", "admission")
    check_pause(u.hostname)
    op.remaining()
    conn = http.client.HTTPSConnection(u.hostname)
    sock = None
    try:
        sock = connect(u.hostname, op)
        conn.sock = sock
        with phase_socket(sock, op, "headers", HEADERS_TIMEOUT):
            conn.request("GET", (u.path or "/") + ("?" + u.query if u.query else ""),
                         headers={"Accept":"image/jpeg,image/png,image/webp,image/gif" if image else "application/atom+xml, application/opds+json, application/json, application/opensearchdescription+xml",
                                  "Accept-Encoding":"identity","User-Agent":"BookFetch-OPDS/1", **(auth or {})})
            response = conn.getresponse()
        with response:
            if response.status != 200:
                delay = retry_seconds(response.getheader("Retry-After")) if response.status in (429,503) else None
                if response.status == 429 and delay is None:
                    delay = 60
                if delay is not None:
                    pause_origin(u.hostname, delay)
                raise Error("catalog_http_" + str(response.status), "headers", response.status, delay)
            if response.getheader("Content-Encoding","identity").lower() != "identity":
                raise Error("catalog_encoding", "body")
            if image and response.getheader("Content-Type","").split(";")[0].strip().lower() not in ("image/jpeg","image/png","image/webp","image/gif","application/octet-stream"):
                raise Error("cover_media","body")
            ttl=opds_cache.ttl(response,cache_cap) if not auth else 0
            started=time.monotonic()
            data = bytearray()
            while True:
                # Bound idle reads separately from the overall operation deadline.
                with phase_socket(sock, op, "body", BODY_IDLE_TIMEOUT):
                    block = response.read1(min(65536, MAX_FEED + 1 - len(data)))
                if not block:
                    break
                data.extend(block)
                if len(data) > MAX_FEED:
                    raise Error("catalog_size_limit", "body")
            return bytes(data),max(0,ttl-math.ceil(time.monotonic()-started))
    except TimeoutError:
        raise Error("catalog_response_timeout" if op.phase == "headers" else "catalog_read_timeout", op.phase) from None
    except ssl.SSLError:
        raise Error("tls_failed", op.phase) from None
    except http.client.HTTPException:
        raise Error("http_protocol_error", op.phase) from None
    except OSError:
        raise Error("catalog_network_error", op.phase) from None
    finally:
        op.clear_socket()
        conn.close()
        if sock is not None:
            sock.close()


def once(url, auth=None):
    from server import opds
    key,cap=opds_cache.feed_key(url,auth)
    data,ttl=response_data(url,auth,cache_cap=cap)
    if key is not None and ttl:
        try:
            # Cache only parsed, valid feeds or actual OpenSearch XML.
            cached_data=data
            if key[1]=="discovery_root":
                links=opds.search_links(data)
                cached_data=json.dumps({"links":[{"rel":"search","href":href,"type":media} for href,media in links]},ensure_ascii=False).encode()
                valid=True
            elif key[1]=="discovery":
                root=opds.ElementTree.fromstring(data)
                valid=root.tag in ("{http://a9.com/-/spec/opensearch/1.1/}OpenSearchDescription",
                                   "{http://a9.com/-/spec/opensearch/1.0/}OpenSearchDescription")
            else:
                opds.parse_feed(data,url)
                valid=True
            if valid:
                op=_CURRENT.get()
                if op is not None:
                    op.share_until=time.monotonic()+ttl
                if key[1] in ("discovery","discovery_root"):
                    opds_cache.FEEDS.put(key,cached_data,ttl)
        except (engine.ProviderError,ValueError,opds.ElementTree.ParseError):
            pass
    return data


def fetch(url, headers, attempt):
    from server import opds
    host = opds.catalog_url(url).hostname
    op = _CURRENT.get()
    if op is None:
        return run(host, lambda: fetch(url, headers, attempt))
    key,_=opds_cache.feed_key(url,headers)
    cache_key=key if key is not None and key[1] in ("discovery","discovery_root") else None
    cached=None if op.refresh else opds_cache.FEEDS.get(cache_key)
    if cached is not None:
        opds_progress.update(phase="cache")
        return cached
    flight_key=(key,op.refresh) if key is not None else None
    with opds_guard.FLIGHTS.hold(flight_key,op.remaining,lambda:opds_progress.update(phase="shared_wait")) as (flight,leader):
        if not leader:
            return flight["data"]
        cached=None if op.refresh else opds_cache.FEEDS.get(cache_key)
        if cached is not None:
            opds_progress.update(phase="cache")
            return cached
        check_pause(host)
        try:
            ticket=opds_guard.CIRCUIT.enter(host)
        except opds_guard.CircuitOpen as error:
            raise Error("catalog_circuit_open","admission",retry_after=error.retry_after) from None
        outcome="neutral"
        try:
            op.share_until=0
            data=_fetch_retries(url,headers,attempt,op,host)
            if flight is not None and op.share_until>time.monotonic():
                flight["data"]=data
                flight["until"]=op.share_until
            outcome="success"
            return data
        except engine.ProviderError as error:
            if str(error) in TRANSIENT or (str(error)=="catalog_deadline" and not op.cancelled.is_set()):
                outcome="failure"
            elif str(error) not in ("catalog_cancelled","catalog_deadline","catalog_busy","catalog_cooldown","catalog_http_429"):
                outcome="success"
            raise
        finally:
            opds_guard.CIRCUIT.finish(host,ticket,outcome)


def _fetch_retries(url,headers,attempt,op,host):
    while True:
        try:
            op.remaining()
            check_pause(host)
            opds_progress.update(phase="request",attempt=1+op.retry_count,retries=op.retry_count,next_attempt=None,retry_delay=None)
            data=attempt(url,headers) if headers else attempt(url)
            op.remaining()
            return data
        except engine.ProviderError as error:
            op.check_cancel()
            code=str(error)
            LOG.warning("OPDS host=%s request=%s phase=%s code=%s",host,op.request_id,
                        getattr(error,"phase",None) or op.phase,code)
            if code not in TRANSIENT and code!="catalog_deadline" or not op.retries:
                raise
            delay=max(min(MAX_RETRY_DELAY,random.uniform(.5,1.5)*(2**min(op.retry_count,5))),
                      getattr(error,"retry_after",None) or 0)
            # Do not keep a worker asleep for an arbitrarily long remote cooldown.
            # The origin pause remains enforced for subsequent operations.
            if delay>MAX_RETRY_DELAY or time.monotonic()+delay>=op.total_deadline:
                raise
            op.retries-=1
            opds_progress.update(phase="retry_wait",next_attempt=2+op.retry_count,retry_delay=math.ceil(delay),last_error=code)
            op.wait_retry(delay)
            check_pause(host)
            op.next_attempt()


def diagnostic(error):
    code = str(error)
    status = getattr(error, "upstream_status", None)
    if status is None and code.startswith("catalog_http_") and code[13:].isdigit():
        status = int(code[13:])
    return {"code":code,"phase":getattr(error,"phase",None),
            "upstream_status":status,"retry_after":getattr(error,"retry_after",None),
            "request_id":getattr(error,"request_id",None) or secrets.token_hex(8),"stale":False}
