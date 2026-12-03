"""Classify reviewed Gitleaks false positives without disabling scanner rules."""
import json
import subprocess
import sys
from pathlib import Path

RULE = "generic-api-key"
REVIEWED = {
    "docs/provenance-snapshots.json": ("782fce1cfac7033a11dd6483e8c2f8847a9a2696", {44, 76, 98, 125, 131, 147, 192, 193, 194, 196, 197, 198, 252, 283, 288}),
    "SOURCE-MANIFEST.json": ("434193652a0d5e074e6f76b264331a4324248167", {30, 61}),
    "tests/test_server.py": ("434193652a0d5e074e6f76b264331a4324248167", {1289}),
}

# Explicit current-to-historical line mapping for the unchanged mocked fixture.
# Git-mode classification continues to use only the original commit and line.
CURRENT_RELOCATIONS = {"tests/test_server.py": {1396: 1289}}


def historical_line(path, commit, number):
    data = subprocess.check_output(["git", "show", f"{commit}:{path}"])
    return data.splitlines()[number - 1]


def current_line(path, number):
    file = Path(path)
    if file.is_symlink() or not file.is_file() or Path.cwd() not in file.resolve().parents:
        raise ValueError("Invalid reviewed path")
    return file.read_bytes().splitlines()[number - 1]


def classify(mode, findings, old_line=historical_line, new_line=current_line):
    if mode not in ("git", "dir") or not isinstance(findings, list):
        raise ValueError("Invalid scanner report")
    accepted, unexpected, seen = 0, 0, set()
    for item in findings:
        if not isinstance(item, dict):
            unexpected += 1
            continue
        path = item.get("File")
        line = item.get("StartLine")
        commit = item.get("Commit", "")
        if mode == "dir" and isinstance(path, str) and path.startswith("/repo/"):
            path = path[len("/repo/"):]
        if not isinstance(path, str) or type(line) is not int:
            unexpected += 1
            continue
        entry = REVIEWED.get(path)
        relocations = CURRENT_RELOCATIONS.get(path, {}) if mode == "dir" else {}
        original = relocations.get(line, line)
        key = (path, original)
        valid = (
            entry is not None and original in entry[1] and key not in seen
            and (mode != "dir" or line not in relocations.values() or line in relocations)
            and item.get("RuleID") == RULE and item.get("EndLine") == line
            and ((mode == "git" and commit == entry[0])
                 or (mode == "dir" and not commit))
        )
        seen.add(key)
        if valid and mode == "dir":
            try:
                valid = new_line(path, line) == old_line(path, entry[0], original)
            except (OSError, ValueError, IndexError, subprocess.SubprocessError):
                valid = False
        if valid:
            accepted += 1
        else:
            unexpected += 1
    return accepted, unexpected


def main():
    if len(sys.argv) != 4:
        raise SystemExit("Usage: check_history_findings.py MODE REPORT SCANNER_EXIT")
    mode, report, exit_code = sys.argv[1:]
    findings = json.loads(Path(report).read_text(encoding="utf-8"))
    if findings is None:
        findings = []
    if not isinstance(findings, list) or not (
        (exit_code == "0" and not findings) or (exit_code == "23" and findings)
    ):
        raise SystemExit("Invalid report or scanner exit status")
    accepted, unexpected = classify(mode, findings)
    print(f"{mode}: {len(findings)} raw findings; {accepted} reviewed false positives; {unexpected} unexpected")
    if unexpected:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
