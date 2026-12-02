"""Fail CI on retired branding outside the reviewed exact-line exceptions."""
import hashlib
import json
import os
import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "scripts/brand_exceptions.json"
PATTERN = re.compile("ya" + r"[-_ ]?books|\b" + "ya" + r"ui\b", re.IGNORECASE)


# Exact Git blob identities of the documentation-only PNGs reviewed in DOCS-004.
# Other binary files still fail closed; changing a screenshot requires review.
SCREENSHOTS = {
    "docs/screenshots/desktop-account.png": "0d508c1dc235b15b6780151193c971f527636f40",
    "docs/screenshots/desktop-add-books.png": "6a5a0e51179e1f3af381e438931843447f4d22b6",
    "docs/screenshots/desktop-audio-limits.png": "91754ae38c5527a4ecd688a20118cb779c3cccc9",
    "docs/screenshots/desktop-direct-link.png": "950983de82ae4ed7899ac75a6acaca334de25828",
    "docs/screenshots/desktop-downloads.png": "7d84b7820f6b905b22bd363dc3b0ccaf95f466b7",
    "docs/screenshots/desktop-export.png": "aff1e29b5dc301eccc430d0d692ab96b763043b6",
    "docs/screenshots/desktop-opds.png": "55644faad51fdfbe29f1c866743a52d1ed00610f",
    "docs/screenshots/desktop-profiles.png": "e6e3e9c79761fc2e1171f5fcfc17294f68589df3",
    "docs/screenshots/desktop-storage.png": "0ccb490ff46cff69d824757e27a953a75743c421",
    "docs/screenshots/desktop-users.png": "3b814fdeaef57b872a82c9405ee7f3675075ca1a",
    "docs/screenshots/mobile-add-books.png": "d68359df7759c851ded33f8327ca2a1a8c13286b",
    "docs/screenshots/mobile-downloads.png": "30ffe6437ee0962af95b64df3ee33bc1e32b4fa9",
    "docs/screenshots/mobile-system.png": "00fd8312fd4616d71455acb735acdb93c029872a",
}


def checked_screenshot(root, name):
    path = root / name
    if path.is_symlink() or not path.is_file() or root not in path.resolve().parents:
        raise ValueError(f"Unsafe screenshot: {name}")
    data = path.read_bytes()
    digest = hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
    if not data.startswith(b"\x89PNG\r\n\x1a\n") or digest != SCREENSHOTS[name]:
        raise ValueError(f"Unreviewed screenshot content: {name}")


def tracked(root):
    raw = subprocess.check_output(["git", "ls-files", "--stage", "-z"], cwd=root)
    result = []
    seen = set()
    for entry in raw.split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        mode, _, stage = meta.decode("ascii").split()
        name = os.fsdecode(name)
        if stage != "0" or mode not in {"100644", "100755"} or name in seen:
            raise ValueError(f"Unexpected tracked file type or stage: {name}")
        seen.add(name)
        result.append(name)
    return result


def read_text(root, name):
    path = root / name
    if path.is_symlink() or not path.is_file() or root not in path.resolve().parents:
        raise ValueError(f"Unsafe tracked file: {name}")
    return path.read_text(encoding="utf-8")


def audit(root, names, exceptions):
    if not isinstance(exceptions, dict):
        raise ValueError("Invalid branding exception manifest")
    expected = Counter()
    for name, lines in exceptions.items():
        if (not isinstance(name, str) or name == MANIFEST
                or not isinstance(lines, list) or not lines
                or any(not isinstance(line, str) or not PATTERN.search(line)
                       or "\n" in line or "\r" in line for line in lines)):
            raise ValueError(f"Invalid branding exception: {name}")
        expected.update((name, line) for line in lines)
    actual = Counter()
    errors = []
    for name in sorted(names):
        if PATTERN.search(name):
            errors.append(f"Retired branding in filename: {name}")
        if name in SCREENSHOTS:
            checked_screenshot(root, name)
            continue
        content = read_text(root, name)
        if name == MANIFEST:
            # The manifest is review metadata, not application content.
            continue
        for number, line in enumerate(content.splitlines(), 1):
            if PATTERN.search(line):
                key = (name, line)
                actual[key] += 1
                if actual[key] > expected[key]:
                    errors.append(f"Unexpected retired branding: {name}:{number}")
    for (name, _), count in (expected - actual).items():
        errors.append(f"Stale branding exception: {name} ({count})")
    return errors, sum(actual.values())


def main():
    names = tracked(ROOT)
    if MANIFEST not in names:
        raise ValueError("Branding exception manifest must be tracked")
    exceptions = json.loads(read_text(ROOT, MANIFEST))
    errors, count = audit(ROOT, names, exceptions)
    for error in errors:
        print(error)
    if errors:
        raise SystemExit(1)
    print(f"Branding audit: {len(names)} tracked files; {count} reviewed exception lines; no unexpected retired identifiers.")


if __name__ == "__main__":
    main()
