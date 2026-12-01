"""Collect dependency metadata from the actual runtime image; no app imports or network."""
import importlib.metadata as md
import json
from pathlib import Path
import platform
import re
import subprocess
import sys


def command(*args):
    return subprocess.check_output(args, text=True, timeout=30).strip()


def collect():
    python = []
    for dist in md.distributions():
        m = dist.metadata
        name, version = m.get("Name"), dist.version
        if not name or not version:
            raise ValueError("Missing package name/version")
        python.append({
            "name": name, "version": version,
            "license_expression": m.get("License-Expression", ""),
            "license": m.get("License", ""),
            "license_classifiers": [c for c in m.get_all("Classifier", []) if c.startswith("License ::")],
            "license_files": m.get_all("License-File", []),
            "installed_notice_paths": [
                str(p) for p in (dist.files or [])
                if ".dist-info/" in str(p) and re.search(r"/(?:licenses/|LICENSE|COPYING|NOTICE)", str(p), re.I)
            ],
        })
    debian = []
    for row in command("dpkg-query", "-W", "-f", r"${db:Status-Abbrev}\t${binary:Package}\t${Version}\n").splitlines():
        status, name, version = row.split("\t")
        if status.startswith("ii"):
            notice = Path("/usr/share/doc") / name.split(":")[0] / "copyright"
            debian.append({"name": name, "version": version,
                           "copyright_path": str(notice) if notice.is_file() else None})
    return {
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "python": sorted(python, key=lambda p:p["name"].lower()),
        "debian": sorted(debian, key=lambda p:p["name"]),
        "ffmpeg_version": command("ffmpeg", "-version"),
        "ffmpeg_license": command("ffmpeg", "-L"),
        "os_release": Path("/etc/os-release").read_text(encoding="utf-8"),
    }


def pinned(data):
    seen = set()
    lines = []
    for item in data["python"]:
        name, version = item["name"], item["version"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.!+_-]*", version):
            raise ValueError("Unexpected package metadata")
        key = re.sub(r"[-_.]+", "-", name).lower()
        if key in seen:
            raise ValueError("Duplicate distribution")
        seen.add(key)
        lines.append(f"{name}=={version}")
    if not {"fastapi", "uvicorn", "httpx", "pillow"} <= seen:
        raise ValueError("Runtime package inventory incomplete")
    return "\n".join(sorted(lines, key=str.lower)) + "\n"


def verify_lock(inventory, lock_text):
    def parse(text):
        result = {}
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            match = re.fullmatch(r"([A-Za-z0-9][A-Za-z0-9._-]*)==([A-Za-z0-9][A-Za-z0-9.!+_-]*)", line)
            if not match:
                raise ValueError(f"Invalid exact requirement: {line}")
            name, version = match.groups()
            name = re.sub(r"[-_.]+", "-", name).lower()
            if name in result:
                raise ValueError(f"Duplicate locked distribution: {name}")
            result[name] = version
        return result

    expected = parse(lock_text)
    actual = parse(pinned(inventory))
    if expected != actual:
        missing = sorted(expected.keys() - actual.keys())
        extra = sorted(actual.keys() - expected.keys())
        changed = sorted(k for k in expected.keys() & actual.keys() if expected[k] != actual[k])
        raise ValueError(f"Lock mismatch: missing={missing}, extra={extra}, changed={changed}")
    print(f"Verified {len(actual)} exact runtime package versions against lock")


def verify_audit(inventory, report):
    expected = {re.sub(r"[-_.]+", "-", p["name"]).lower():p["version"] for p in inventory["python"]}
    found = {}
    for dep in report["dependencies"]:
        name = re.sub(r"[-_.]+", "-", dep["name"]).lower()
        if "skip_reason" in dep or name in found or "vulns" not in dep:
            raise ValueError(f"Unverified or duplicate package: {name}")
        found[name] = dep["version"]
        if dep["vulns"]:
            raise ValueError(f"Known vulnerabilities reported for {name}")
    if found != expected:
        raise ValueError("Audit did not cover the exact runtime package versions")


if __name__ == "__main__":
    if sys.argv[1:] == ["collect"]:
        print(json.dumps(collect(), indent=2, ensure_ascii=False))
    elif len(sys.argv) == 3 and sys.argv[1] == "requirements":
        print(pinned(json.loads(Path(sys.argv[2]).read_text())), end="")
    elif len(sys.argv) == 4 and sys.argv[1] == "verify-lock":
        verify_lock(json.loads(Path(sys.argv[2]).read_text()), Path(sys.argv[3]).read_text())
    elif len(sys.argv) == 4 and sys.argv[1] == "verify":
        verify_audit(json.loads(Path(sys.argv[2]).read_text()), json.loads(Path(sys.argv[3]).read_text()))
    else:
        sys.exit("Usage: dependency_inventory.py collect | requirements INVENTORY | verify INVENTORY AUDIT | verify-lock INVENTORY LOCK")
