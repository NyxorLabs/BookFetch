"""Record exact Git blob identity and change status, not a copyright determination."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from collections import defaultdict, Counter

ROOT = Path(__file__).resolve().parents[1]
KEYS = {"current", "imported", "predecessor1", "predecessor2", "mit"}
SHA = re.compile(r"[0-9a-f]{40}")


def valid_files(files):
    if not isinstance(files, dict) or not files:
        raise ValueError("Missing blob inventory")
    for path, digest in files.items():
        if not isinstance(path, str) or not path or not isinstance(digest, str) or not SHA.fullmatch(digest):
            raise ValueError("Invalid blob identity")
    return files


def tracked(root):
    data = subprocess.check_output(["git", "ls-files", "--stage", "-z"], cwd=root)
    result = {}
    for entry in data.split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        mode, digest, stage = meta.decode("ascii").split()
        path = os.fsdecode(name)
        if stage != "0" or mode not in {"100644", "100755"} or path in result:
            raise ValueError(f"Unexpected tracked file: {path}")
        result[path] = digest
    return valid_files(result)


def index(files):
    result = defaultdict(list)
    for path, digest in files.items():
        result[digest].append(path)
    return {k: sorted(v) for k, v in result.items()}


def build(current, snapshot, manifest, comparison):
    valid_files(current)
    if snapshot.get("schema") != 1 or set(snapshot["snapshots"]) != KEYS:
        raise ValueError("Invalid provenance snapshot")
    trees = snapshot["snapshots"]
    for row in trees.values():
        if not isinstance(row.get("repository"), str) or not SHA.fullmatch(row.get("revision", "")):
            raise ValueError("Invalid snapshot revision")
        valid_files(row["files"])
    baseline = trees["current"]["files"]
    if comparison.get("schema") != 1 or comparison.get("baseline") != trees["current"]["revision"]:
        raise ValueError("Comparison baseline mismatch")
    if comparison.get("clearance") is not False:
        raise ValueError("Unexpected clearance claim")
    targets, sources = comparison["target_files"], comparison["source_files"]
    if comparison["pairs"] != len(targets) * len(sources) or not targets or not sources:
        raise ValueError("Incomplete comparison coverage")
    if len(set(targets)) != len(targets) or len({(s["snapshot"], s["path"]) for s in sources}) != len(sources):
        raise ValueError("Duplicate comparison scope")
    for t in targets:
        if t not in baseline:
            raise ValueError("Unknown comparison target")
    for s in sources:
        if s["snapshot"] not in ("predecessor1", "predecessor2") or s["path"] not in trees[s["snapshot"]]["files"]:
            raise ValueError("Unknown comparison source")
    if manifest["commit"] != trees["imported"]["revision"] or manifest["source"] != trees["imported"]["repository"]:
        raise ValueError("Import manifest revision mismatch")
    imported = trees["imported"]["files"]
    lookup = {k: index(trees[k]["files"]) for k in KEYS - {"current"}}
    imported_rows = []
    for path, digest in sorted(valid_files(manifest["files"]).items()):
        paths = lookup["imported"].get(digest, [])
        status = "same_path" if imported.get(path) == digest else "other_path" if paths else "not_matched"
        imported_rows.append({"path": path, "blob": digest, "status": status, "matching_paths": paths})
    rows = []
    for path, digest in sorted(current.items()):
        status = "new" if path not in baseline else "unchanged" if baseline[path] == digest else "changed"
        rows.append({"path": path, "blob": digest, "baseline_status": status,
                     "exact_matches": {k: v[digest] for k, v in sorted(lookup.items()) if digest in v},
                     "rights_status": "pending_manual_review"})
    return {"schema": 1, "public_release_clearance": False,
            "baseline": trees["current"]["revision"],
            "snapshot_counts": {k: len(v["files"]) for k, v in sorted(trees.items())},
            "files": rows, "removed_since_baseline": sorted(baseline.keys() - current.keys()),
            "import_manifest": imported_rows, "comparison": comparison,
            "summary": {"baseline_status": dict(Counter(r["baseline_status"] for r in rows)),
                        "import_manifest_status": dict(Counter(r["status"] for r in imported_rows)),
                        "exact_match_counts": {k: sum(k in r["exact_matches"] for r in rows) for k in sorted(lookup)}},
            "limitations": ["Git index identity and recorded limited exact-line comparison are not copyright analysis.",
                            "CI does not fetch or recompare predecessor source text.",
                            "No file is marked cleared. New or changed code and historical sources require review."]}


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: provenance.py OUTPUT")
    def load(name):
        return json.loads((ROOT / name).read_text(encoding="utf-8"))
    report = build(tracked(ROOT), load("docs/provenance-snapshots.json"),
                   load("SOURCE-MANIFEST.json"), load("docs/provenance-comparison.json"))
    Path(sys.argv[1]).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Source provenance: {len(report['files'])} tracked blobs; {report['comparison']['pairs']} recorded historical comparison pairs; {len(report['comparison']['matches'])} runs.")
    print(json.dumps(report["summary"], sort_keys=True))
    print("Public release clearance: false; manual rights review remains open.")


if __name__ == "__main__":
    main()
