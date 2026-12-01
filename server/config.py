"""Canonical BookFetch configuration and fresh data-directory safety checks."""
import os


def getenv(name, default=None):
    if not name.startswith("BOOKFETCH_"):
        raise ValueError("Expected BOOKFETCH configuration key")
    return os.environ.get(name, default)


# A new BookFetch installation must use its own data directory.
DATABASE_NAME = "bookfetch.sqlite3"
LEGACY_DATA_MARKERS = ("yabooks.sqlite3", "yabooks.sqlite3-wal",
                       "yabooks.sqlite3-shm", "yabooks.sqlite3-journal",
                       ".yabooks-instance.lock", ".yabooks-update.json")


def reject_legacy_data(root):
    from pathlib import Path
    root = Path(root)
    for name in LEGACY_DATA_MARKERS:
        if os.path.lexists(root / name):
            raise RuntimeError("Legacy YaBooks data detected. Use a separate BookFetch data directory; automatic migration is disabled.")
