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
