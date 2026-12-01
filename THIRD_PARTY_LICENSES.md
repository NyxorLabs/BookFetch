# Third-party licenses

## Included source notice

The attributed search contribution from stepan163s/yandex-book-api is covered by the MIT notice at [server/LICENSE-yandex-book-api.txt](server/LICENSE-yandex-book-api.txt). Preserve this notice in source and binary distributions; the MIT terms apply to that contribution independently of the proposed BookFetch license.

## Dependencies and runtime

Python dependencies are listed in requirements-server.txt and requirements-server-test.txt. The container also installs FFmpeg from Debian packages and uses the Python base image. Each component remains under its respective license. Exact resolved dependency versions, their full license texts, FFmpeg build configuration and corresponding source obligations must be verified for the final published image. This is a preliminary notice inventory, not a complete SBOM or license-compliance certification.

See AUTHORS.md and NOTICE.md for upstream provenance and the independent-release gate.

## Runtime evidence (SEC-001)

The private CI artifact bookfetch-dependency-review now records the actual image's package versions and available license metadata, Debian copyright paths and FFmpeg license/build output. Review missing or ambiguous notices and binary distribution obligations before release. See [SEC-001](docs/SEC-001.md). This is not a complete license inventory.

## LICENSING-001 (alpha.36)

The runtime image contains the project license, notice, authors and third-party inventory under /app/licenses, plus the MIT notice in /app/server. CI retains license-evidence.json from that same image: exact notice bytes (base64 and SHA-256), Python package metadata references, Debian binary and source package names/versions, common Debian license texts and Python interpreter notice candidates. Missing notices are reported, not silently treated as cleared. Native components bundled in wheels, base image layers, completeness of notices, license compatibility and corresponding-source availability still require separate review. This evidence is not a permission grant or complete source bundle. FFmpeg and other third-party components keep their own terms.

Alpha.36.1 adds license-review.json and license-review.md: a review queue for the installed Python distributions and Debian binary/source package versions, notice references, and FFmpeg configuration. Debian labels are not normalized SPDX expressions, and missing, legacy, compound or unclear declarations require manual review. Candidate source lookups are not verified corresponding-source archives. All rows remain pending review; do not infer redistribution approval from the report.
