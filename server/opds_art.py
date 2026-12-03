"""Bounded same-origin OPDS raster previews, using opaque short-lived handles."""
import io
import secrets
import threading
import time
import warnings
from collections import OrderedDict
from urllib.parse import urlsplit

from PIL import Image, ImageOps
from server import engine, opds_cache, opds_net

MAX_BYTES=2*1024*1024
MAX_PIXELS=8_000_000
MAX_HANDLES=2048
TTL=1800
_HANDLES=OrderedDict()
_LOCK=threading.Lock()


def issue(catalog,url):
    from server import opds
    if opds.catalog_url(url).hostname!=opds.catalog_url(catalog["url"]).hostname:
        raise engine.ProviderError("invalid_cover_origin")
    token=secrets.token_urlsafe(24)
    with _LOCK:
        now=time.monotonic()
        while _HANDLES and (len(_HANDLES)>=MAX_HANDLES or next(iter(_HANDLES.values()))[0]<=now):
            _HANDLES.popitem(last=False)
        _HANDLES[token]=(now+TTL,opds_cache.fingerprint(catalog),url)
    return token


def resolve(catalog,token):
    from server import opds
    with _LOCK:
        entry=_HANDLES.get(token)
    if not entry or entry[0]<=time.monotonic() or entry[1]!=opds_cache.fingerprint(catalog):
        raise engine.ProviderError("cover_unavailable")
    url=entry[2]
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


def fetch(catalog,token,cache=None):
    from server import opds
    url=resolve(catalog,token)
    u=opds.catalog_url(url)
    cache=opds_cache.COVERS if cache is None else cache
    key=opds_cache.cover_key(catalog,url)
    cap=getattr(cache,"max_age",opds_cache.CAPS["cover"])
    cached=cache.get(key)
    if cached is not None:
        return cached

    def load():
        cached=cache.get(key)
        if cached is not None:
            return cached
        raw,ttl=opds_net.response_data(url,opds.auth_headers(catalog,url),image=True,
                                      cache_cap=cap if key else 0)
        try:
            jpeg=normalize(raw)
        except Exception:
            raise opds_net.Error("cover_invalid","body") from None
        cache.put(key,jpeg,ttl)
        return jpeg

    return opds_net.run(u.hostname,load,"cover")
