"""Bounded, session-scoped progress of a single catalog operation."""
import contextvars
import threading
import time
from contextlib import contextmanager

_CURRENT=contextvars.ContextVar("opds_progress",default=None)
_LOCK=threading.Lock()
_ACTIVE={}
LIMIT=64
SESSION_LIMIT=4


class Busy(Exception):
    pass


@contextmanager
def track(session,catalog_id,progress_id):
    key=(session,catalog_id,progress_id)
    entry={"phase":"preparing","attempt":1,"max_attempts":None,"retries":0,"started":time.monotonic()}
    with _LOCK:
        if key in _ACTIVE or len(_ACTIVE)>=LIMIT or sum(k[0]==session for k in _ACTIVE)>=SESSION_LIMIT:
            raise Busy()
        _ACTIVE[key]=entry
    token=_CURRENT.set(key)
    try:
        yield
    finally:
        _CURRENT.reset(token)
        with _LOCK:
            _ACTIVE.pop(key,None)


def update(**fields):
    key=_CURRENT.get()
    if key is None:
        return
    with _LOCK:
        entry=_ACTIVE.get(key)
        if entry is not None:
            entry.update(fields)


def read(session,catalog_id,progress_id):
    with _LOCK:
        entry=_ACTIVE.get((session,catalog_id,progress_id))
        if entry is None:
            return {"phase":"pending"}
        return {**{k:v for k,v in entry.items() if k!="started"},
                "elapsed":max(0,int(time.monotonic()-entry["started"]))}


def current():
    key=_CURRENT.get()
    return read(*key) if key is not None else None
