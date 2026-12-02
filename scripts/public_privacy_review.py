"""Inventory privacy-review candidates in reachable Git history; never print values."""
import argparse
import collections
import json
import re
import subprocess

PATTERNS = {
    "email": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    "private_ipv4": re.compile(r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b"),
    "host_path": re.compile(r"/(?:mnt|home|root|Users)/[^\s\"'<>]+"),
    "local_hostname": re.compile(r"\b[A-Za-z0-9.-]+\.(?:local|lan|internal)\b", re.I),
    "url_userinfo": re.compile(r"https?://[^/\s@]+@[^/\s]+", re.I),
}


def git(*args):
    return subprocess.check_output(["git", *args])


def is_github_noreply(address):
    value = address.lower()
    return value == "noreply@github.com" or value.endswith(("@users.noreply.github.com", "@noreply.github.com"))


def inventory(terms=()):
    patterns = dict(PATTERNS)
    for i, term in enumerate(terms, 1):
        if not term:
            raise ValueError("Empty private search term")
        patterns[f"private_term_{i}"] = re.compile(re.escape(term), re.I)
    objects = {}
    for entry in git("rev-list", "--objects", "--all").decode("utf-8").splitlines():
        sha, _, path = entry.partition(" ")
        objects[sha] = path
    counts = collections.Counter()
    findings = []
    skipped = collections.Counter()
    for sha, path in objects.items():
        if git("cat-file", "-t", sha).strip() != b"blob":
            continue
        data = git("cat-file", "blob", sha)
        if b"\x00" in data:
            skipped["binary"] += 1
            continue
        try:
            content = data.decode("utf-8")
        except UnicodeDecodeError:
            skipped["non_utf8"] += 1
            continue
        counts["text_blobs"] += 1
        for line, value in enumerate(content.splitlines(), 1):
            kinds = [name for name, pattern in patterns.items() if pattern.search(value)]
            for kind in kinds:
                counts[kind] += 1
            if kinds:
                findings.append({"blob": sha, "path": path, "line": line, "categories": kinds})
    commits = git("log", "--all", "--format=%H%x09%ae%x09%ce").decode("utf-8").splitlines()
    emails = set()
    non_noreply = 0
    for row in commits:
        _, author, committer = row.split("\t")
        addresses = {address for address in (author, committer) if address}
        real_addresses = {address for address in addresses
                          if not is_github_noreply(address)}
        emails.update(real_addresses)
        non_noreply += bool(real_addresses)
    return {
        "reachable_commits": len(commits),
        "non_noreply_commits": non_noreply,
        "distinct_non_noreply_addresses": len(emails),
        "counts": dict(counts),
        "skipped": dict(skipped),
        "findings": findings,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--locations", action="store_true", help="Include local review locations; keep output private.")
    parser.add_argument("--term", action="append", default=[], help="Optional private search terms for a local run only.")
    args = parser.parse_args()
    result = inventory(args.term)
    if not args.locations:
        result.pop("findings")
    print(json.dumps(result, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
