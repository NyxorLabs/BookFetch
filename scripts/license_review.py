"""Produce a conservative manual license-review register, not a clearance decision."""
import base64
from collections import Counter
import json
from pathlib import Path
import re
import sys

if __package__:
    from .license_evidence import verify
else:
    from license_evidence import verify

ROOT = Path(__file__).resolve().parents[1]
COPYLEFT = re.compile(r"(?<![A-Za-z])(?:A?GPL|LGPL|GFDL|MPL|EPL|CDDL|CC-BY-SA|GNU (?:Affero |Lesser |Library )?General Public License)(?![A-Za-z])", re.I)
RESTRICTED = re.compile(r"non[- ]?commercial|non[- ]?free|proprietary|all rights reserved|LicenseRef-", re.I)


def flags(text):
    result = []
    if COPYLEFT.search(text):
        result.append("possible_copyleft_or_source_obligations")
    if RESTRICTED.search(text):
        result.append("possible_restriction_or_custom_terms")
    return result


def dep5(text):
    if not re.match(r"\AFormat:\s*\S*(?:copyright-format/1\.0|dep5)\S*", text, re.I):
        return None
    return sorted(set(m.strip() for m in re.findall(r"^License:[ \t]*(.+)$", text, re.M | re.I) if m.strip()))


def build(inventory, evidence):
    # Caller validates hashes and package coverage before generating the report.
    py_by_name = {re.sub(r"[-_.]+", "-", row["name"]).lower(): row for row in inventory["python"]}
    python = []
    for row in evidence["python"]:
        meta = py_by_name[re.sub(r"[-_.]+", "-", row["name"]).lower()]
        expression = meta.get("license_expression", "")
        legacy = meta.get("license", "")
        classifiers = meta.get("license_classifiers", [])
        f = flags(" ".join([expression, legacy, *classifiers]))
        if not expression:
            f.append("no_modern_license_expression")
        if not any((expression, legacy, classifiers)):
            f.append("no_declared_license")
        if not row["notices"]:
            f.append("missing_notice")
        if re.search(r"\b(?:AND|OR|WITH)\b", expression):
            f.append("compound_expression_review")
        python.append({**row, "license_expression": expression, "legacy_license": legacy,
                       "license_classifiers": classifiers, "declared_license_files": meta.get("license_files", []),
                       "flags": sorted(set(f)), "status": "pending_manual_review"})
    debian = []
    groups = {}
    for row in evidence["debian"]:
        labels = set()
        f = []
        if not row["notices"]:
            f.append("missing_notice")
        for notice in row["notices"]:
            raw = base64.b64decode(evidence["blobs"][notice["sha256"]], validate=True)
            content = raw.decode("utf-8", errors="replace")
            parsed = dep5(content)
            if parsed is None:
                f.append("unstructured_copyright_review")
            else:
                labels.update(parsed)
                if not parsed:
                    f.append("no_dep5_license_labels")
            f.extend(flags(" ".join(parsed or [])))
        item = {**row, "dep5_license_labels": sorted(labels), "flags": sorted(set(f)),
                "status": "pending_manual_review"}
        debian.append(item)
        key = (row["source"], row["source_version"])
        group = groups.setdefault(key, {"source": key[0], "version": key[1],
                                         "binary_packages": [], "flags": set()})
        group["binary_packages"].append(row["name"])
        group["flags"].update(f)
    sources = []
    for key in sorted(groups):
        g = groups[key]
        sources.append({**g, "binary_packages": sorted(g["binary_packages"]),
                        "flags": sorted(g["flags"]), "source_archive_status": "not_verified",
                        "status": "pending_manual_review"})
    version = inventory["ffmpeg_version"]
    license_text = inventory["ffmpeg_license"]
    ffmpeg = {"build": version, "license_output": license_text,
              "gpl_enabled": bool(re.search(r"(?:^|\s)--enable-gpl(?:\s|$)", version)),
              "nonfree_enabled": bool(re.search(r"(?:^|\s)--enable-nonfree(?:\s|$)", version)),
              "version3_enabled": bool(re.search(r"(?:^|\s)--enable-version3(?:\s|$)", version)),
              "flags": flags(license_text), "status": "pending_manual_review"}
    return {"schema": 1, "public_release_clearance": False, "python": python, "debian": debian,
            "debian_sources": sources, "ffmpeg": ffmpeg,
            "limitations": ["Metadata declarations and DEP-5 labels are not legal conclusions.",
                            "Source package identities are not verified corresponding-source archives.",
                            "Native wheel libraries and base image obligations require independent review.",
                            "No dependency is marked cleared."]}


def cell(value):
    return str(value).replace("|", r"\|").replace("\r", " ").replace("\n", " ") or "—"


def markdown(report):
    py, deb, sources = report["python"], report["debian"], report["debian_sources"]
    counts = Counter(flag for row in [*py, *deb] for flag in row["flags"])
    lines = ["# Dependency license review (not clearance)", "",
             f"Python distributions: {len(py)}; Debian binaries: {len(deb)}; distinct Debian source versions: {len(sources)}.",
             "All entries pending manual review. Public release clearance: false.", "",
             "## Review flags", ""]
    lines.extend(f"- {k}: {v}" for k, v in sorted(counts.items()))
    lines += ["", "## Python declarations", "", "| Package | Version | Expression or legacy metadata | Review flags |",
              "| --- | --- | --- | --- |"]
    for row in py:
        declaration = row["license_expression"] or row["legacy_license"] or "; ".join(row["license_classifiers"])
        lines.append("| " + " | ".join(cell(v) for v in (row["name"], row["version"], declaration[:240], ", ".join(row["flags"]))) + " |")
    ff = report["ffmpeg"]
    lines += ["", "## FFmpeg", "",
              f"- --enable-gpl: {ff['gpl_enabled']}",
              f"- --enable-nonfree: {ff['nonfree_enabled']}",
              f"- --enable-version3: {ff['version3_enabled']}",
              "", "Exact build and license output and per-binary DEP-5 labels, notices and source groupings are in license-review.json.",
              "", "## Limitations", ""]
    lines.extend("- " + item for item in report["limitations"])
    return "\n".join(lines) + "\n"


def main():
    if len(sys.argv) != 5:
        sys.exit("Usage: license_review.py INVENTORY EVIDENCE JSON_OUT MD_OUT")
    inventory, evidence = (json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3])
    verify(inventory, evidence, ROOT)
    report = build(inventory, evidence)
    Path(sys.argv[3]).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    Path(sys.argv[4]).write_text(markdown(report), encoding="utf-8")


if __name__ == "__main__":
    main()
