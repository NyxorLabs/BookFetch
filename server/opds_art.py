"""Bounded same-origin OPDS raster previews, using opaque short-lived handles."""
import io
import secrets
import threading
import time
import warnings
from collections import OrderedDict
from urllib.parse import urlsplit

from PIL import Image, ImageOps
from server import engine

MAX_BYTES=2*1024*1024
MAX_PIXELS=8_000_000
MAX_HANDLES=2048
TTL=1800
_HANDLES=OrderedDict()
_LOCK=threading.Lock()
_SLOTS=threading.BoundedSemaphore(6)


def issue(catalog,url):
    from server import opds
    if opds.catalog_url(url).hostname!=opds.catalog_url(catalog["url"]).hostname:
        raise engine.ProviderError("invalid_cover_origin")
    token=secrets.token_urlsafe(24)
    with _LOCK:
        now=time.monotonic()
        while _HANDLES and (len(_HANDLES)>=MAX_HANDLES or next(iter(_HANDLES.values()))[0]<=now):
            _HANDLES.popitem(last=False)
        _HANDLES[token]=(now+TTL,catalog["id"],catalog["url"],url)
    return token


def resolve(catalog,token):
    from server import opds
    with _LOCK:
        entry=_HANDLES.get(token)
    if not entry or entry[0]<=time.monotonic() or entry[1:3]!=(catalog["id"],catalog["url"]):
        raise engine.ProviderError("cover_unavailable")
    url=entry[3]
    if opds.catalog_url(url).hostname!=opds.catalog_url(catalog["url"]).hostname:
        raise engine.ProviderError("invalid_cover_origin")
    return url


def normalize(data):
    if not 0<len(data)<=MAX_BYTES:
        raise ValueError("Invalid image size")
    with warnings.catch_warnings():
        warnings.simplefilter("error",Image.DecompressionBombWarning)
        with Image.open(io.BytesIO(data),formats=["JPEG","PNG","WEBP","GIF"]) as source:
            if source.width*source.height>MAX_PIXELS:
                raise ValueError("Image too large")
            image=ImageOps.exif_transpose(source)
            image.thumbnail((256,384))
            rgba=image.convert("RGBA")
            canvas=Image.new("RGB",rgba.size,"white")
            canvas.paste(rgba,mask=rgba.getchannel("A"))
            result=io.BytesIO()
            canvas.save(result,format="JPEG",quality=82)
            return result.getvalue()


def fetch(catalog,token):
    from server import opds
    url=resolve(catalog,token)
    u=opds.catalog_url(url)
    if not _SLOTS.acquire(blocking=False):
        raise engine.ProviderError("cover_busy")
    conn=None
    try:
        # PinnedHTTPS checks public IPs and verifies TLS; credentials are same-origin.
        conn=engine.PinnedHTTPS(u.hostname,timeout=5)
        conn.request("GET",(u.path or "/")+("?" + u.query if u.query else ""),
                     headers={"Accept":"image/jpeg,image/png,image/webp,image/gif",
                              "Accept-Encoding":"identity","User-Agent":"BookFetch-OPDS/1",
                              **opds.auth_headers(catalog,url)})
        if conn.sock is not None:
            conn.sock.settimeout(8)
        with conn.getresponse() as response:
            if response.status!=200 or response.getheader("Content-Encoding","identity").lower()!="identity":
                raise ValueError("Unsupported response")
            if response.getheader("Content-Type","").split(";")[0].strip().lower() not in ("image/jpeg","image/png","image/webp","image/gif","application/octet-stream"):
                raise ValueError("Unsupported media")
            data=bytearray()
            deadline=time.monotonic()+12
            while True:
                if time.monotonic()>deadline:
                    raise ValueError("Image timeout")
                block=response.read1(min(65536,MAX_BYTES+1-len(data)))
                if not block:
                    break
                data.extend(block)
                if len(data)>MAX_BYTES:
                    raise ValueError("Image too large")
            return normalize(bytes(data))
    except Exception:
        raise engine.ProviderError("cover_unavailable") from None
    finally:
        if conn is not None:
            conn.close()
        _SLOTS.release()
