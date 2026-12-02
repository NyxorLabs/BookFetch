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
