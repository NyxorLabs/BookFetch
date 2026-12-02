"""Promote an already published stable image without rebuilding it."""
import argparse
import json
import re
if __package__:
    from .registry_retry import run_docker, PERMANENT, transient
else:
    from registry_retry import run_docker, PERMANENT, transient

REPOSITORY = "ghcr.io/nyxorlabs/bookfetch"
STABLE = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
PRERELEASE = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+-(?:alpha|beta|rc)\.[0-9]+(?:\.[0-9]+)*")
DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
REVISION = re.compile(r"[0-9a-f]{40}")


def version_tuple(version):
    if not STABLE.fullmatch(version):
        raise ValueError("Expected a stable version")
    return tuple(map(int, version.split(".")))


def decision(candidate, candidate_digest, current, current_digest):
    if current is None:
        return "promote"
    a, b = version_tuple(candidate), version_tuple(current)
    if a < b:
        return "skip"
    if a == b:
        if candidate_digest != current_digest:
            raise ValueError("Same stable version has conflicting digests")
        return "unchanged"
    return "promote"


def docker(*args):
    return run_docker(*args).stdout.strip()


def registry_digest(ref, missing_ok=False):
    result = run_docker("buildx", "imagetools", "inspect", ref,
                        "--format", "{{.Manifest.Digest}}", check=False)
    if result.returncode:
        error = result.stderr.lower()
        if missing_ok and (
            "manifest unknown" in error or "no such manifest" in error
            or f"{ref.lower()}: not found" in error
        ) and not PERMANENT.search(error) and not transient(error):
            return None
        raise RuntimeError("Registry lookup failed for " + ref)
    digest = result.stdout.strip()
    if not DIGEST.fullmatch(digest):
        raise ValueError("Unexpected registry digest")
    return digest


def image_config(digest):
    ref = f"{REPOSITORY}@{digest}"
    docker("pull", "--platform", "linux/amd64", ref)
    info = json.loads(docker("image", "inspect", ref, "--format", "{{json .}}"))
    if info["Os"] != "linux" or info["Architecture"] != "amd64":
        raise ValueError("Unexpected image platform")
    return info


def promote(version, revision, expected_digest=None, expected_id=None):
    if PRERELEASE.fullmatch(version):
        print("Prerelease: latest is unchanged.")
        return
    version_tuple(version)
    if not REVISION.fullmatch(revision):
        raise ValueError("Invalid source revision")
    if not expected_digest and not expected_id:
        raise ValueError("Expected an audited digest or image ID")
    candidate = registry_digest(f"{REPOSITORY}:{version}")
    if expected_digest and candidate != expected_digest:
        raise ValueError("Version tag differs from audited digest")
    info = image_config(candidate)
    labels = info["Config"]["Labels"]
    if labels.get("org.opencontainers.image.version") != version or labels.get("org.opencontainers.image.revision") != revision:
        raise ValueError("Published image version/revision mismatch")
    if expected_id and info["Id"] != expected_id:
        raise ValueError("Published image differs from tested image ID")
    latest = f"{REPOSITORY}:latest"
    current_digest = registry_digest(latest, missing_ok=True)
    current = None
    if current_digest:
        current = image_config(current_digest)["Config"]["Labels"].get("org.opencontainers.image.version", "")
        version_tuple(current)
    action = decision(version, candidate, current, current_digest)
    if action != "promote":
        print(f"latest: {action}; current stable version {current}")
        return
    docker("buildx", "imagetools", "create", "--prefer-index=false",
           "--tag", latest, f"{REPOSITORY}@{candidate}")
    if registry_digest(latest) != candidate:
        raise RuntimeError("latest manifest digest verification failed")
    print(f"latest -> {version} @ {candidate}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("revision")
    parser.add_argument("--expected-digest")
    parser.add_argument("--expected-id")
    args = parser.parse_args()
    promote(args.version, args.revision, args.expected_digest, args.expected_id)


if __name__ == "__main__":
    main()
