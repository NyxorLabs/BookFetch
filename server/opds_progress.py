"""Bounded, session-scoped progress and cancellation of a catalog operation."""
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
    entry={"phase":"preparing","attempt":1,"max_attempts":None,"retries":0,"started":time.monotonic(),"cancel":threading.Event()}
    with _LOCK:
        if key in _ACTIVE or len(_ACTIVE)>=LIMIT or sum(k[0]==session for k in _ACTIVE)>=SESSION_LIMIT:
            raise Busy()
        _ACTIVE[key]=entry
    token=_CURRENT.set((key,entry))
    try:
        yield
    finally:
        _CURRENT.reset(token)
        with _LOCK:
            if _ACTIVE.get(key) is entry:
                del _ACTIVE[key]


def cancel_event():
    context=_CURRENT.get()
    return context[1]["cancel"] if context is not None else None


def cancel(session,catalog_id,progress_id):
    with _LOCK:
        entry=_ACTIVE.get((session,catalog_id,progress_id))
        if entry is None:
            return False
        entry["cancel"].set()
        entry["phase"]="cancelled"
        return True


def update(**fields):
    context=_CURRENT.get()
    if context is None:
        return
    key,entry=context
    with _LOCK:
        if _ACTIVE.get(key) is entry and not entry["cancel"].is_set():
            entry.update(fields)


def read(session,catalog_id,progress_id):
    with _LOCK:
        entry=_ACTIVE.get((session,catalog_id,progress_id))
        if entry is None:
            return {"phase":"pending"}
        return {**{k:v for k,v in entry.items() if k not in ("started","cancel")},
                "elapsed":max(0,int(time.monotonic()-entry["started"]))}


def current():
    context=_CURRENT.get()
    return read(*context[0]) if context is not None else None
