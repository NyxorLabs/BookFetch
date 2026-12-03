"""Bounded disposable persistent cache of normalized anonymous OPDS covers."""
import logging
import os
import re
import stat
import struct
import tempfile
import threading
import time
from pathlib import Path

from server import config

LOG=logging.getLogger(__name__)
HEADER=struct.Struct("!dd")
NAME=re.compile(r"[a-f0-9]{64}\.jpgc")
MAX_IMAGE=2*1024*1024


def setting(name,default,maximum):
    value=config.getenv(name,str(default))
    try:
        result=int(value)
        if 0<=result<=maximum:
            return result
    except (TypeError,ValueError):
        pass
    LOG.warning("Invalid OPDS cover cache limit; using default")
    return default


class DiskCache:
    def __init__(self,root,max_bytes=256*1024*1024,max_age=86400,max_entries=8192,clock=time.time):
        self.root=Path(root)
        self.max_bytes=max_bytes
        self.max_age=max_age
        self.max_entries=max_entries
        self.clock=clock
        self.lock=threading.Lock()

    @classmethod
    def configured(cls,root):
        return cls(root,setting("BOOKFETCH_OPDS_COVER_CACHE_MIB",256,4096)*1024*1024,
                   setting("BOOKFETCH_OPDS_COVER_CACHE_TTL",86400,2592000))

    def _path(self,key):
        if not isinstance(key,str) or not re.fullmatch(r"[a-f0-9]{64}",key):
            return None
        return self.root/(key+".jpgc")

    def _ensure(self):
        if self.root.parent.is_symlink() or self.root.is_symlink():
            raise OSError("Invalid cover cache directory")
        self.root.mkdir(mode=0o700,parents=True,exist_ok=True)
        if self.root.is_symlink() or not self.root.is_dir():
            raise OSError("Invalid cover cache directory")

    def _read_header(self,path,now,read=False):
        fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
        with os.fdopen(fd,"rb") as handle:
            info=os.fstat(handle.fileno())
            if not stat.S_ISREG(info.st_mode) or not HEADER.size<info.st_size<=MAX_IMAGE+HEADER.size:
                raise ValueError("Invalid cache file")
            created,expires=HEADER.unpack(handle.read(HEADER.size))
            if not created<=now<min(expires,created+self.max_age):
                raise ValueError("Expired cache file")
            if read:
                data=handle.read(MAX_IMAGE+1)
                if len(data)!=info.st_size-HEADER.size or not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
                    raise ValueError("Invalid cached JPEG")
                return data
            return info

    def _prune(self,now):
        items=[]
        for path in self.root.iterdir():
            if not NAME.fullmatch(path.name):
                continue
            try:
                info=self._read_header(path,now)
                items.append((info.st_mtime_ns,info.st_size,path))
            except (OSError,ValueError,struct.error):
                path.unlink(missing_ok=True)
        total=sum(i[1] for i in items)
        items.sort()
        while items and (total>self.max_bytes or len(items)>self.max_entries):
            _,size,path=items.pop(0)
            path.unlink(missing_ok=True)
            total-=size

    def get(self,key):
        path=self._path(key)
        if path is None or not self.max_bytes or not self.max_age:
            return None
        with self.lock:
            try:
                self._ensure()
            except OSError:
                return None
            try:
                data=self._read_header(path,self.clock(),True)
                os.utime(path,None,follow_symlinks=False)
                return data
            except FileNotFoundError:
                return None
            except (OSError,ValueError,struct.error):
                try:
                    path.unlink(missing_ok=True)
                except OSError:
                    pass
                return None

    def put(self,key,data,seconds):
        path=self._path(key)
        if path is None or min(seconds,self.max_age)<=0 or not 0<len(data)<=MAX_IMAGE or len(data)+HEADER.size>self.max_bytes:
            return
        with self.lock:
            temp=None
            try:
                self._ensure()
                now=self.clock()
                # Atomically publish one image, then enforce the LRU limit.
                with tempfile.NamedTemporaryFile(dir=self.root,prefix=".cover-",delete=False) as handle:
                    temp=Path(handle.name)
                    handle.write(HEADER.pack(now,now+min(seconds,self.max_age)))
                    handle.write(data)
                os.replace(temp,path)
                self._prune(now)
            except OSError:
                LOG.warning("OPDS disk cover cache unavailable")
            finally:
                if temp is not None:
                    try:
                        temp.unlink(missing_ok=True)
                    except OSError:
                        pass

    def cleanup(self):
        with self.lock:
            try:
                self._ensure()
                for path in self.root.glob(".cover-*"):
                    if path.is_file() or path.is_symlink():
                        path.unlink(missing_ok=True)
                self._prune(self.clock())
            except OSError:
                LOG.warning("OPDS disk cover cache cleanup unavailable")
