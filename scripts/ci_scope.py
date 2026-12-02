"""Select lightweight checks for explicitly recognized non-runtime changes."""
import fnmatch
import os
import re
import subprocess
from pathlib import Path

SHA = re.compile(r"[0-9a-f]{40}")
DOCS = (
    "README.md", "README.en.md", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md",
    "docs/*.md", "docs/screenshots/*.png", "docs/assets/*.svg",
    ".github/ISSUE_TEMPLATE/*", ".github/PULL_REQUEST_TEMPLATE.md",
)
SPECIALIZED = (
    "catalog/**", "deploy/examples/**",
    "scripts/check_catalog_render.py", "scripts/smoke_catalog.py",
    "scripts/check_install_examples.py", "scripts/check_history_findings.py",
    "scripts/public_privacy_review.py", "tests/test_history_findings.py",
    "tests/test_public_privacy_review.py",
    ".github/workflows/truenas-catalog.yml",
    ".github/workflows/install-examples.yml", ".github/workflows/history-audit.yml",
)


def needs_full(paths):
    # Unknown paths and empty diffs take the full route. Release, build, license,
    # provenance, application and CI routing changes must never be skipped.
    return not paths or any(
        not any(fnmatch.fnmatchcase(path, pattern) for pattern in DOCS + SPECIALIZED)
        for path in paths
    )


def changed_paths(base, head, pull_request=False):
    for revision in (base, head):
        if not SHA.fullmatch(revision) or revision == "0" * 40:
            raise ValueError("Invalid revision")
    if pull_request:
        base = subprocess.check_output(["git", "merge-base", base, head], text=True).strip()
    raw = subprocess.check_output(
        ["git", "diff", "--no-renames", "--name-only", "-z", base, head, "--"]
    )
    return [os.fsdecode(name) for name in raw.split(b"\0") if name]


def main():
    event = os.environ.get("GITHUB_EVENT_NAME", "")
    full = True
    if event in ("push", "pull_request"):
        try:
            full = needs_full(changed_paths(
                os.environ.get("BASE_SHA", ""), os.environ.get("HEAD_SHA", ""),
                pull_request=event == "pull_request",
            ))
        except (ValueError, OSError, subprocess.SubprocessError):
            print("Unable to determine changed paths; running full CI.")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as handle:
        handle.write(f"full={str(full).lower()}\n")
    print("Selected:", "full server validation" if full else "lightweight validation")


if __name__ == "__main__":
    main()
