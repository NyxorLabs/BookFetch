"""Fail closed on missing coverage or non-deferred HIGH/CRITICAL findings."""
import json
import sys
from pathlib import Path

# Only Debian binary packages from the FFmpeg source package, not arbitrary dependencies.
FFMPEG_PACKAGES = frozenset({"ffmpeg", "libavcodec61", "libavdevice61",
    "libavfilter10", "libavformat61", "libavutil59", "libpostproc58",
    "libswresample5", "libswscale8"})


def verify(report, image_id):
    if not isinstance(report, dict) or report.get("SchemaVersion") != 2:
        raise ValueError("Invalid Trivy report schema")
    metadata = report.get("Metadata", {})
    if report.get("ArtifactType") != "container_image" or metadata.get("ImageID") != image_id:
        raise ValueError("Image identity mismatch")
    os_info = metadata.get("OS", {})
    if os_info.get("Family") != "debian" or not os_info.get("Name") or os_info.get("EOSL"):
        raise ValueError("Expected supported Debian OS")
    results = report.get("Results")
    if not isinstance(results, list) or not any(r.get("Class") == "os-pkgs" and r.get("Type") == "debian" for r in results):
        raise ValueError("Missing Debian package scan")
    counts = dict.fromkeys(("UNKNOWN", "LOW", "MEDIUM", "HIGH", "CRITICAL"), 0)
    deferred = 0
    blocked = 0
    for result in results:
        for vuln in result.get("Vulnerabilities") or []:
            severity = vuln.get("Severity")
            if severity not in counts or not vuln.get("VulnerabilityID") or not vuln.get("PkgName"):
                raise ValueError("Malformed vulnerability record")
            counts[severity] += 1
            if severity in ("HIGH", "CRITICAL"):
                fixed = vuln.get("FixedVersion")
                if fixed is not None and not isinstance(fixed, str):
                    raise ValueError("Malformed fixed version")
                is_deferred = (result.get("Class") == "os-pkgs"
                    and result.get("Type") == "debian"
                    and vuln["PkgName"] in FFMPEG_PACKAGES
                    and not (fixed or "").strip())
                if is_deferred:
                    deferred += 1
                else:
                    blocked += 1
                print("DEFERRED" if is_deferred else "BLOCKING", severity,
                      vuln["VulnerabilityID"], vuln["PkgName"],
                      vuln.get("InstalledVersion", ""), "fixed:", fixed or "not available")
    print("Image vulnerability counts:", json.dumps(counts, sort_keys=True))
    print(f"FFmpeg unfixed HIGH/CRITICAL deferred: {deferred}; blocking: {blocked}")
    return blocked == 0

def main():
    report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    image_id = Path(sys.argv[2]).read_text(encoding="utf-8").strip()
    if not image_id.startswith("sha256:") or len(image_id) != 71:
        raise ValueError("Invalid expected image ID")
    return 0 if verify(report, image_id) else 1

if __name__ == "__main__":
    sys.exit(main())
