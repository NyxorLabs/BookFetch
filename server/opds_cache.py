"""Conservative, process-local HTTP cache for explicitly cacheable anonymous OPDS."""
import contextvars
import hashlib
import hmac
import json
import re
import secrets
import threading
import time
from collections import OrderedDict
from contextlib import contextmanager

_SECRET=secrets.token_bytes(32)
_SCOPE=contextvars.ContextVar("opds_cache_scope",default=None)
CAPS={"root":60,"discovery":3600,"discovery_root":3600,"search":60,"section":60,"cover":86400}


def fingerprint(catalog):
    # Configuration changes, including credential rotation, invalidate old handles.
    return hmac.new(_SECRET,json.dumps(catalog,sort_keys=True,separators=(",",":")).encode(),hashlib.sha256).hexdigest()


def cover_key(catalog,url):
    # Stable across restarts; only anonymous sources may enter the disk cache.
    if not anonymous(catalog):
        return None
    return hashlib.sha256(json.dumps([catalog,url],sort_keys=True,separators=(",",":")).encode()).hexdigest()


def anonymous(catalog):
    return catalog.get("auth_type","none")=="none"


@contextmanager
def scope(catalog,purpose):
    token=_SCOPE.set((fingerprint(catalog),purpose) if anonymous(catalog) else None)
    try:
        yield
    finally:
        _SCOPE.reset(token)


def feed_key(url,auth):
    context=_SCOPE.get()
    if context is None or auth:
        return None,0
    return (context[0],context[1],url),CAPS[context[1]]


def ttl(response,cap):
    # No implicit heuristics; ambiguous or restrictive directives bypass cache.
    if not cap or response.getheader("Vary") or response.getheader("Set-Cookie"):
        return 0
    raw=response.getheader("Cache-Control","")
    directives=[v.strip().lower() for v in raw.split(",")]
    names={v.split("=",1)[0].strip() for v in directives}
    if names & {"no-store","no-cache","private","must-revalidate","proxy-revalidate","s-maxage"}:
        return 0
    ages=[v.split("=",1)[1].strip().strip('"') for v in directives if v.startswith("max-age=")]
    age=response.getheader("Age","0")
    if len(ages)!=1 or not re.fullmatch(r"[0-9]{1,10}",ages[0]) or not re.fullmatch(r"[0-9]{1,10}",age):
        return 0
    return max(0,min(cap,int(ages[0])-int(age)))


class Cache:
    def __init__(self,max_bytes,max_entries):
        self.max_bytes=max_bytes
        self.max_entries=max_entries
        self.bytes=0
        self.entries=OrderedDict()
        self.lock=threading.Lock()

    def get(self,key):
        if key is None:
            return None
        with self.lock:
            entry=self.entries.get(key)
            if entry is None:
                return None
            if entry[0]<=time.monotonic():
                self._drop(key)
                return None
            self.entries.move_to_end(key)
            return entry[1]

    def _drop(self,key):
        self.bytes-=len(self.entries.pop(key)[1])

    def put(self,key,data,seconds):
        if key is None or seconds<=0 or len(data)>self.max_bytes:
            return
        with self.lock:
            if key in self.entries:
                self._drop(key)
            while self.entries and (self.bytes+len(data)>self.max_bytes or len(self.entries)>=self.max_entries):
                self._drop(next(iter(self.entries)))
            self.entries[key]=(time.monotonic()+seconds,data)
            self.bytes+=len(data)


FEEDS=Cache(16*1024*1024,256)
COVERS=Cache(64*1024*1024,2048)
