# Development

Use Python 3.13, FFmpeg and Docker with the Compose plugin. Work in a tracked checkout of the repository.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-server-test.txt
.venv/bin/python scripts/check_server_boundary.py
.venv/bin/python scripts/check_brand.py
docker compose build
```

Server CI also checks browser JavaScript, runtime dependency locks, security evidence and offline upgrade behavior. Version changes on main can trigger GHCR publication after successful CI; documentation-only commits do not republish the existing version. See [PUBLISH](PUBLISH.md), [release notes](RELEASE-004.md), [release conditions](RELEASE.md), and [development history](DEVELOPMENT-HISTORY.md).

For deployment use the [installation guide](DEPLOY-002.md). Do not use production credentials or data in development tests.

## Internal configuration (not installer options)

`BOOKFETCH_RESUME_DIR`, `BOOKFETCH_RENDER_CACHE_DIR`, `BOOKFETCH_JOB_AUDIO_LIMITS` and `BOOKFETCH_AUDIO_RESULT_REPORT` are worker-process settings created by the application, not supported operator configuration. `BOOKFETCH_REVISION` is a Docker build argument for image provenance. Python runtime flags in the Dockerfile are image implementation details. User-facing configuration is documented in the [environment reference](../README.md#переменные-окружения).

## Maintainer records

[Security audits](SEC-002.md) · [Licensing](LICENSING.md) · [Publication](PUBLISH.md) · [TrueNAS preflight](TRUENAS-006.md) · [Development history](DEVELOPMENT-HISTORY.md). These are not end-user guides.

## Runtime dependency pins

`requirements-server.txt` declares direct dependencies and their bounds; `requirements-server-lock.txt` records the exact runtime package versions. Docker installs the direct requirements under those constraints. The test manifest explicitly includes the pinned list so GitHub's Python dependency graph can discover the concrete versions. Keep the two manifests compatible. CI compares the actual image inventory with the pinned list and audits the image and Python dependencies. A manifest-format change alone does not publish an application version.

## CI-001 — validation routing

Server CI remains triggered on every main push and pull request. A lightweight full-history checkout computes the complete Git diff (without rename folding), and skips the heavy build only if all changed paths belong to explicitly documented non-runtime categories. Unknown paths, invalid/missing revisions, empty diffs, release or workflow changes and manual or scheduled runs select full validation. Lightweight runs retain branding and README Compose-snippet equality checks. Installation example runtime tests run on actual example or checker changes, and catalog tests retain their existing specialized triggers. The full history audit still runs on every main push. Full Server CI is scheduled for Mondays at 03:23 UTC and remains manually runnable. Scheduled runs do not publish. No mandatory publication checks have been removed.

Initial CI-001 validation at ad36d63d8ab75a152a30dce040e857ed8c8c9479 passed: Server CI 46927233019 selected the full route for workflow changes, completed its test job and skipped publishing. Installation examples 46927233102 and history audit 46927233107 also passed. This documentation-only follow-up is intended to exercise the lightweight route on a real push, without rebuilding or republishing an image.

## COMICS-001-SERVER — deferred comic archive fix

Status: planned; defer implementation until Android comic acceptance is complete. Do not change the current server version or publish a container for this task yet.

- Current server adapter rejects the source-provided external comic archive origin in `server/yandex.py`.
- Owner's TrueNAS diagnostics on 2026-12-07 (DIAG-003–005): HEAD returned 403 with and without authentication; ordinary GET returned 403 without authentication and 200 with authentication. One temporary archive, 27,922,342 bytes, passed ZIP CRC and decoding of all 306 JPEG pages; no encryption markers were detected. Temporary archive removed. These observations establish technical behavior for one tested item, not general export permission or a documented token audience.
- Revisit the server comic adapter after Android acceptance, using the observed results and the reviewed Android implementation as evidence. Verify authorized export and credential scope before enabling authenticated CDN access; preserve TLS verification, explicit access-denial handling, public-address validation, credential isolation and archive protection checks. No official-client impersonation.
- Acceptance: synthetic transport and archive regression tests; an authorized CBZ saved and opened in an external reader, original page bytes/order retained, ComicInfo metadata correct; verify queue, cancellation, progress, limits, and cleanup. Confirm EPUB/audio regressions are absent. Run full server CI before a separately approved release.
- PDF remains a separate future feature.

### COMICS-002A-SERVER — preview duplication regression

Status: planned together with COMICS-001-SERVER. Android alpha.8 introduced a shared original-page selection for CBZ/PDF, tested against the owner's local example containing 153 original JPEGs and 153 paired smaller previews. Server source review on 2026-12-07 confirms that `server/prepare_cbz.py` currently counts all raster entries and copies all ZIP entries except the old ComicInfo.xml; it does not distinguish paired previews. Port only the verified page-selection rule (exact source naming convention, matching original, smaller dimensions and aspect ratio); preserve real repeated pages, unmatched entries, source image bytes and correct page order. Validate all source entries before filtering and update ComicInfo PageCount. Test against synthetic fixtures, including orphan/ambiguous previews and intentional repeats. No original user content in the repository. Review server attachment naming separately if a collision issue is reproduced. The owner's later screenshot clarified that the reported runtime error concerned an audiobook, not this comic; see AUDIO-002-SERVER. This preview regression remains independently confirmed by source review. Server runtime and release unchanged.

## AUDIO-002-SERVER — restricted audiobook availability

Status: planned, shared with Android AUDIO-002. Diagnosis complete.

07.12.2026: AUDIO-DIAG-001–003 on TrueNAS for «Самая страшная книга. Черные легенды»: can_be_listened=true, 28 tracks; no offline/download variants and no book-level export. Track 1 available (3532 s), track 2 partial-available (2040 of 2830 s), tracks 3–28 unavailable. Only the first two have streaming M3U8 references. Official app screenshot shows a free excerpt, separate purchase from 498 RUB, and inclusion in subscription from 25 December. The API response and official UI agree: full access is not currently offered under the account's subscription. No download transport or transcoding defect established. Do not infer export rights from listening access.

Planned: classify explicit per-track availability and distinguish preview-only, incomplete access, and full listening access without suitable authorized offline files. Provide localized RU/EN messages before transfer; explain that complete access is required and that export must be authorized. Show availability in search/details only when supported by reliable source fields; unknown remains unknown. Do not guess subscription dates or prices, infer purchase requirement solely from missing links, reconstruct streams, silently skip chapters, or weaken access/protection checks. Add synthetic regression tests for 1 available + 1 partial + 26 unavailable, mixed availability, missing/unknown availability, fully accessible tracks without offline references, valid complete authorized exports, and explicit denial. Preserve existing queue/retry behavior and valid audio exports. No runtime or version change in this documentation commit. Target version to be agreed separately.
