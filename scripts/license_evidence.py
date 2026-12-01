"""Collect bounded license evidence from a built image; no network or app imports."""
import base64
import hashlib
import importlib.metadata as md
import json
from pathlib import Path
import re
import subprocess
import sys
import sysconfig

PROJECT = ("LICENSE", "NOTICE.md", "AUTHORS.md", "THIRD_PARTY_LICENSES.md")
MIT = "server/LICENSE-yandex-book-api.txt"
LIMIT = 8 * 1024 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_notice(path, roots, blobs):
    path = Path(path)
    if not path.is_file():
        return None
    resolved = path.resolve(strict=True)
    if not any(root == resolved or root in resolved.parents for root in roots):
        raise ValueError(f"Notice outside allowed paths: {path}")
    with resolved.open("rb") as stream:
        data = stream.read(LIMIT + 1)
    if not data or len(data) > LIMIT:
        raise ValueError(f"Empty or oversized notice: {path}")
    key = digest(data)
    blobs.setdefault(key, base64.b64encode(data).decode("ascii"))
    return {"path": str(path), "sha256": key}


def collect():
    blobs = {}
    py_roots = {Path(sysconfig.get_path(k)).resolve() for k in ("purelib", "platlib")}
    python = []
    for dist in md.distributions():
        name = dist.metadata.get("Name")
        if not name or not dist.version:
            raise ValueError("Missing distribution identity")
        files = []
        for p in sorted(dist.files or [], key=str):
            if ".dist-info/" in str(p) and re.search(r"/(?:licenses/|LICENSE|COPYING|NOTICE)", str(p), re.I):
                item = read_notice(dist.locate_file(p), py_roots, blobs)
                if item:
                    files.append(item)
        python.append({"name": name, "version": dist.version, "notices": files})
    doc = Path("/usr/share/doc").resolve()
    common = Path("/usr/share/common-licenses").resolve()
    debian = []
    fmt = r"\t".join("$" + "{" + k + "}" for k in ("db:Status-Abbrev", "binary:Package", "Version", "source:Package", "source:Version")) + r"\n"
    for line in subprocess.check_output(["dpkg-query", "-W", "-f", fmt], text=True, timeout=30).splitlines():
        status, name, version, source, source_version = line.split("\t")
        if not status.startswith("ii"):
            continue
        notice = read_notice(doc / name.split(":")[0] / "copyright", {doc, common}, blobs)
        debian.append({"name": name, "version": version, "source": source, "source_version": source_version,
                       "notices": [notice] if notice else []})
    common_notices = [read_notice(p, {common}, blobs) for p in sorted(common.iterdir()) if p.is_file()]
    stdlib = Path(sysconfig.get_path("stdlib")).resolve()
    interpreter = [item for p in (stdlib / "LICENSE.txt", Path("/usr/local/LICENSE"))
                   if (item := read_notice(p, {stdlib, Path("/usr/local")}, blobs))]
    root = Path("/app")
    project = {name: read_notice(root / "licenses" / name, {root}, blobs) for name in PROJECT}
    project[MIT] = read_notice(root / MIT, {root}, blobs)
    return {"schema": 1, "python": sorted(python, key=lambda p:p["name"].lower()),
            "debian": sorted(debian, key=lambda p:p["name"]), "common": common_notices,
            "interpreter": interpreter, "project": project, "blobs": blobs}


def identities(rows, canonical=False):
    result = {}
    for p in rows:
        name, version = p["name"], p["version"]
        if not isinstance(name, str) or not name or not isinstance(version, str) or not version:
            raise ValueError("Invalid package identity")
        if canonical:
            name = re.sub(r"[-_.]+", "-", name).lower()
        if name in result:
            raise ValueError(f"Duplicate package: {name}")
        result[name] = version
    return result


def verify(inventory, evidence, root):
    if evidence.get("schema") != 1:
        raise ValueError("Unsupported license evidence schema")
    blobs = evidence["blobs"]
    for key, encoded in blobs.items():
        data = base64.b64decode(encoded, validate=True)
        if not data or len(data) > LIMIT or digest(data) != key:
            raise ValueError("Invalid notice content hash or size")
    referenced = set()

    def check(ref):
        if not isinstance(ref, dict) or not isinstance(ref.get("path"), str) or ref.get("sha256") not in blobs:
            raise ValueError("Missing or invalid notice reference")
        referenced.add(ref["sha256"])

    for ecosystem in ("python", "debian"):
        rows = evidence[ecosystem]
        if identities(rows, ecosystem == "python") != identities(inventory[ecosystem], ecosystem == "python"):
            raise ValueError(f"License evidence does not cover exact {ecosystem} inventory")
        missing = []
        for row in rows:
            if ecosystem == "debian" and not all(isinstance(row.get(k), str) and row[k] for k in ("source", "source_version")):
                raise ValueError("Missing Debian source identity")
            notices = row["notices"]
            if not isinstance(notices, list):
                raise ValueError("Invalid notice list")
            if not notices:
                missing.append(row["name"])
            for notice in notices:
                check(notice)
        print(f"{ecosystem}: {len(rows)} packages; {len(missing)} without captured notice: {', '.join(missing)}")
    if set(evidence["project"]) != set(PROJECT) | {MIT}:
        raise ValueError("Incorrect project notice inventory")
    for name, ref in evidence["project"].items():
        check(ref)
        if ref["sha256"] != digest((root / name).read_bytes()):
            raise ValueError(f"Project notice mismatch: {name}")
    for kind in ("common", "interpreter"):
        for ref in evidence[kind]:
            check(ref)
        print(f"{kind}: {len(evidence[kind])} notice files")
    if referenced != set(blobs):
        raise ValueError("Unreferenced notice content")
    print(f"License evidence verified: {len(blobs)} unique notice files; legal review remains open.")


if __name__ == "__main__":
    if sys.argv[1:] == ["collect"]:
        print(json.dumps(collect(), indent=2))
    elif len(sys.argv) == 4 and sys.argv[1] == "verify":
        verify(json.loads(Path(sys.argv[2]).read_text()), json.loads(Path(sys.argv[3]).read_text()),
               Path(__file__).resolve().parents[1])
    else:
        sys.exit("Usage: license_evidence.py collect | verify INVENTORY EVIDENCE")
