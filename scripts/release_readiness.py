"""Bind private build evidence to a revision and image; never grant public release."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

REQUIRED = (
    "runtime.json", "image-id.txt", "python-requirements.txt",
    "python-audit.json", "image-audit.json", "trivy-version.txt",
    "license-evidence.json", "license-review.json", "license-review.md",
    "source-provenance.json",
)
GATES = {
    "source_rights": "Establish rightsholders and precise grants for project code.",
    "dependency_rights": "Review Python packages and bundled native components.",
    "corresponding_source": "Verify applicable Debian, base image and FFmpeg redistribution and source obligations.",
    "provider_permissions": "Confirm authorization and permitted uses independently of software licensing.",
    "public_security": "Review exact-image findings under the public release policy.",
    "owner_approval": "Require an explicit reviewed publication and visibility decision.",
}
SEVERITIES = ("UNKNOWN", "LOW", "MEDIUM", "HIGH", "CRITICAL")


def read_inputs(root):
    root = root.resolve()
    data = {}
    for name in REQUIRED:
        path = root / name
        if path.is_symlink() or not path.is_file() or path.resolve().parent != root:
            raise ValueError(f"Missing or unsafe evidence: {name}")
        raw = path.read_bytes()
        if not raw:
            raise ValueError(f"Empty evidence: {name}")
        data[name] = raw
    return data


def build(data, revision):
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("Invalid source revision")
    if set(data) != set(REQUIRED) or any(not v for v in data.values()):
        raise ValueError("Incomplete review packet")
    image_id = data["image-id.txt"].decode("ascii").strip()
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", image_id):
        raise ValueError("Invalid image ID")
    def load(name):
        return json.loads(data[name])
    runtime = load("runtime.json")
    notices = load("license-evidence.json")
    review = load("license-review.json")
    provenance = load("source-provenance.json")
    scan = load("image-audit.json")
    if review.get("public_release_clearance") is not False or provenance.get("public_release_clearance") is not False:
        raise ValueError("Unexpected clearance claim")
    if scan.get("SchemaVersion") != 2 or scan.get("ArtifactType") != "container_image" or scan.get("Metadata", {}).get("ImageID") != image_id:
        raise ValueError("Image scan is not bound to expected image")
    results = scan.get("Results")
    if not isinstance(results, list) or not any(r.get("Class") == "os-pkgs" and r.get("Type") == "debian" for r in results):
        raise ValueError("Missing Debian scan evidence")
    counts = dict.fromkeys(SEVERITIES, 0)
    for result in results:
        for vuln in result.get("Vulnerabilities") or []:
            severity = vuln.get("Severity")
            if severity not in counts:
                raise ValueError("Unknown severity")
            counts[severity] += 1
    for ecosystem in ("python", "debian"):
        if not runtime[ecosystem] or len(runtime[ecosystem]) != len(review[ecosystem]) or len(runtime[ecosystem]) != len(notices[ecosystem]):
            raise ValueError(f"Review coverage mismatch: {ecosystem}")
        if any(row.get("status") != "pending_manual_review" for row in review[ecosystem]):
            raise ValueError(f"Unexpected review status: {ecosystem}")
    if not provenance["files"] or any(row.get("rights_status") != "pending_manual_review" for row in provenance["files"]):
        raise ValueError("Unexpected provenance status")
    return {
        "schema": 1, "revision": revision, "image_id": image_id,
        "public_release_clearance": False, "purpose": "private_candidate_review",
        "gates": {key: {"status": "open", "requirement": value} for key, value in GATES.items()},
        "evidence": {k: {"sha256": hashlib.sha256(v).hexdigest(), "bytes": len(v)} for k, v in sorted(data.items())},
        "coverage": {"python": len(runtime["python"]), "debian": len(runtime["debian"]),
                     "debian_sources": len(review["debian_sources"]), "tracked_blobs": len(provenance["files"]),
                     "notice_contents": len(notices["blobs"])},
        "image_findings": counts,
        "limitations": ["Earlier CI steps validate the actual inventory and audits; this packet binds their outputs by hash.",
                        "No legal review or publication approval is inferred.",
                        "The report is not a signature or a corresponding-source archive."],
    }


def markdown(report):
    lines = ["# Internal release readiness", "",
             "Public release: BLOCKED. This is a private review packet, not clearance.", "",
             f"- Revision: {report['revision']}", f"- Image ID: {report['image_id']}", "",
             "## Coverage", ""]
    lines.extend(f"- {k}: {v}" for k, v in report["coverage"].items())
    lines.extend(["", "## Image findings", ""])
    lines.extend(f"- {k}: {v}" for k, v in report["image_findings"].items())
    lines.extend(["", "## Open release conditions", ""])
    lines.extend(f"- {key}: {value['requirement']}" for key, value in report["gates"].items())
    lines.extend(["", "## Evidence", "", "SHA-256 hashes and byte counts are recorded in release-readiness.json.", "",
                  "## Limitations", ""])
    lines.extend("- " + item for item in report["limitations"])
    return "\n".join(lines) + "\n"


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: release_readiness.py EVIDENCE_DIRECTORY")
    root = Path(sys.argv[1])
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=Path(__file__).resolve().parents[1], text=True).strip()
    report = build(read_inputs(root), revision)
    (root / "release-readiness.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (root / "release-readiness.md").write_text(markdown(report), encoding="utf-8")
    print("Release readiness evidence generated; public release remains blocked.")


if __name__ == "__main__":
    main()
