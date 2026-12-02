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
