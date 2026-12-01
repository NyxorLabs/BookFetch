"""Detect an explicitly bumped application version on a trusted main push."""
import ast
import os
import re
import subprocess
import sys
from pathlib import Path

VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:-(?:alpha|beta|rc)\.[0-9]+(?:\.[0-9]+)*)?")
SHA = re.compile(r"[0-9a-f]{40}")


def read_version(source):
    tree = ast.parse(source)
    values = [
        ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "VERSION" for target in node.targets)
    ]
    if len(values) != 1 or not isinstance(values[0], str) or not VERSION.fullmatch(values[0]):
        raise ValueError("Expected one literal application VERSION")
    return values[0]


def changed(before, after):
    return read_version(before) != read_version(after)


def git_source(revision):
    if not SHA.fullmatch(revision) or revision == "0" * 40:
        raise ValueError("Invalid or missing Git revision")
    return subprocess.check_output(
        ["git", "show", f"{revision}:server/app.py"], text=True
    )


def main():
    before, after = sys.argv[1:]
    current = read_version(git_source(after))
    previous = read_version(git_source(before))
    new = previous != current
    print(f"Release version: {previous} -> {current}; automatic publication: {new}")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as handle:
        handle.write(f"new_version={str(new).lower()}\n")


if __name__ == "__main__":
    main()
