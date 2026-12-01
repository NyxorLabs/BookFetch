"""Fail CI on retired branding outside the reviewed exact-line exceptions."""
import json
import os
import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "scripts/brand_exceptions.json"
PATTERN = re.compile("ya" + r"[-_ ]?books|\b" + "ya" + r"ui\b", re.IGNORECASE)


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
