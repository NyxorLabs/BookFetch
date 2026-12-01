"""Canonical BookFetch configuration with compatibility for legacy deployments."""
import os


def getenv(name, default=None):
    if not name.startswith("BOOKFETCH_"):
        raise ValueError("Expected BOOKFETCH configuration key")
    if name in os.environ:
        return os.environ[name]
    return os.environ.get("YABOOKS_" + name[len("BOOKFETCH_"):], default)
