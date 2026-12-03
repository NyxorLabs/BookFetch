<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="server/bookfetch-logo-dark.svg">
    <img alt="BookFetch by NyxorLabs" src="server/bookfetch-logo-light.svg" width="520">
  </picture>

  <h3>Find. Download. Deliver.</h3>

  <a href="CHANGELOG.md"><img alt="Stable 2.0.11" src="https://img.shields.io/badge/stable-2.0.11-5123f5"></a>
  <a href="https://github.com/NyxorLabs/BookFetch/actions/workflows/server-ci.yml"><img alt="Server CI" src="https://github.com/NyxorLabs/BookFetch/actions/workflows/server-ci.yml/badge.svg"></a>
  <a href="https://github.com/NyxorLabs/BookFetch/pkgs/container/bookfetch"><img alt="Docker GHCR" src="https://img.shields.io/badge/Docker-GHCR-2496ed?logo=docker&logoColor=white"></a>
  <a href="LICENSE"><img alt="Intended license PolyForm Noncommercial" src="https://img.shields.io/badge/license-PolyForm%20Noncommercial-lightgrey"></a>

  <p><a href="README.md">Русский</a> · <b>English</b></p>
  <p><a href="#installation">Installation</a> · <a href="#features">Features</a> · <a href="#screenshots">Screenshots</a> · <a href="#environment-variables">Environment</a> · <a href="#documentation">Documentation</a></p>
</div>

## About BookFetch

**BookFetch** is a self-hosted application for finding books, managing downloads and exporting ebooks, audiobooks and comics to your own library. Manage it from a desktop or mobile browser. Your files and application data stay on your server.

## Features

| | |
| --- | --- |
| 📚 **Discovery** | Search configured sources, browse OPDS catalogs and add series. |
| ⬇️ **Downloads** | Queue, progress, pause/resume and history. |
| 🎧 **Audiobooks** | Audio processing profiles, format selection and export settings. |
| 📖 **Ebooks and comics** | EPUB and CBZ handling. |
| 📂 **Storage** | Configurable data, download and export directories. |
| 🔗 **BookOrbit** | Optional handoff to an import directory. |
| 👥 **Accounts** | Local administrator and reader accounts. |
| 🌗 **Web UI** | Responsive navigation, light/dark themes and Russian/English in version 2.1. |

## Screenshots

![BookFetch desktop — adding books](docs/screenshots/desktop-add-books.png)

<p align="center">
  <img src="docs/screenshots/mobile-add-books.png" alt="Add books — mobile view" width="230">
  <img src="docs/screenshots/mobile-downloads.png" alt="Downloads — mobile view" width="230">
  <img src="docs/screenshots/mobile-system.png" alt="System status — mobile view" width="230">
</p>

Actual 2.0.0 interface, shown in Russian. Mobile views were captured using browser viewport emulation. [All 13 screenshots](docs/screenshots/README.md).

## BookFetch 2.1 — English and Russian

Version 2.1.0 is prepared for stable publication. The release candidate passed all eight operator-reported acceptance checks on TrueNAS, including Android, language selection, persistence, OPDS and BookOrbit export. Choose RU or EN on initial setup, sign-in or the workspace header. Book titles, catalog metadata, profile names and paths are preserved.

The installation examples below still use the published 2.0.11 image until 2.1.0 publication is confirmed. Do not select the new version before the registry tag exists.

[2.1.0 release notes](docs/RELEASE-NOTES-2.1.0.md) · [2.1.0-rc.1 test notes](docs/RELEASE-NOTES-2.1.0-rc.1.md).

## Installation

**Stable version: 2.0.11.** Published Linux/amd64 container for Docker or TrueNAS SCALE 25.10+. No GPU is required for normal operation.

### Docker Compose

Create a fresh dedicated directory. Do not run these commands against an existing library.

```bash
mkdir bookfetch
cd bookfetch
sudo install -d -m 770 -o 568 -g 3000 data storage export
```

Create `compose.yaml`:

```yaml
services:
  bookfetch:
    image: ghcr.io/nyxorlabs/bookfetch:2.0.11
    restart: unless-stopped
    user: "568:3000"
    ports:
      - "127.0.0.1:8788:8788"
    volumes:
      - ./data:/data
      - ./storage:/storage
      - ./export:/bookorbit-drop
    environment:
      BOOKFETCH_YANDEX_ENABLED: "1"
      BOOKFETCH_EXPORT_ENABLED: "0"
      BOOKFETCH_SECURE_COOKIE: "0"
    read_only: true
    tmpfs:
      - /tmp:rw,nosuid,nodev,noexec,size=32m
    cap_drop:
      - ALL
    security_opt:
      - no-new-privileges:true
```

Start the app and obtain a one-time setup code:

```bash
docker compose pull
docker compose up -d
docker compose exec bookfetch python -m server.admin setup-code
```

Open **http://localhost:8788** on the server and create the administrator. To access it from another device, bind to a trusted LAN address instead of 127.0.0.1 or use an HTTPS reverse proxy. Do not expose plain HTTP directly to the internet.

### Ready-to-use configurations

| Scenario | Compose file |
| --- | --- |
| Standard installation | [standard.yaml](deploy/examples/standard.yaml) |
| OPDS only / direct links | [opds.yaml](deploy/examples/opds.yaml) |
| BookOrbit export | [bookorbit.yaml](deploy/examples/bookorbit.yaml) |

Save one file as `compose.yaml` in a fresh installation directory. See the [examples guide](deploy/examples/README.md) for directory permissions and startup commands. No source checkout is required.

### TrueNAS SCALE

In **Apps → Discover → Install via YAML**, create an app named `bookfetch` using the [provided YAML](https://github.com/NyxorLabs/BookFetch/blob/v2.0.11/deploy/truenas.yaml). Create dedicated datasets first, adjust host paths and grant the configured UID/GID write access. See the [installation guide](docs/user-guide.en.md#installation).

The first TrueNAS Community request was declined because the interface was Russian-only. The bilingual RC passed operator acceptance; BookFetch is not in the official catalog.

For Docker Compose and Portainer, `ghcr.io/nyxorlabs/bookfetch:latest` tracks the latest successfully published stable image. Use a versioned tag for reproducible deployments. Alpha, beta and RC releases never update `latest`. The TrueNAS catalog candidate remains version- and digest-pinned.

### Updates

Stop the application and make a consistent backup of its data and configuration before changing image versions. Preserve storage mappings and runtime identity. See the [upgrade guide](docs/user-guide.en.md#updates-and-backups). Automatic migration from the predecessor app is not supported.

## Environment variables

Set these under `environment:` in your Compose file or the TrueNAS custom app. The supplied repository Compose template passes the first seven variables from `.env`; the last one is an advanced container setting, not a Compose substitution. No OAuth credentials are required to start the application.

| Variable | Value | Default | Description |
| --- | --- | --- | --- |
| `BOOKFETCH_YANDEX_ENABLED` | `0` / `1` | `0` → `1` | Enables the Yandex Books source. Does not authorize an account. |
| `BOOKFETCH_OAUTH_CLIENT_ID` | string | `""` | Registered OAuth client ID you are authorized to use. Required for OAuth sign-in. |
| `BOOKFETCH_OAUTH_CLIENT_SECRET` | string | `""` | OAuth client secret if the selected flow and provider require it. Not needed for manual browser sign-in. |
| `BOOKFETCH_OAUTH_CALLBACK_URL` | URL | `""` | Registered callback URL for automatic sign-in. Leave empty for manual sign-in. |
| `BOOKFETCH_EXPORT_ENABLED` | `0` / `1` | `0` | Initial EPUB export destination: `1` selects `/bookorbit-drop`. Saved export settings take precedence; audio export is configured separately. |
| `BOOKFETCH_OPDS_CATALOGS` | JSON | `[]` | Initial OPDS catalog list. Imported when the database catalog list is initialized; use the web UI for subsequent changes. |
| `BOOKFETCH_OPDS_COVER_CACHE_MIB` | Integer | `256` | Persistent cover cache limit in MiB (0–4096; 0 disables). |
| `BOOKFETCH_OPDS_COVER_CACHE_TTL` | Seconds | `86400` | Maximum cover lifetime, subject to origin HTTP policy (0–2592000; 0 disables). |
| `BOOKFETCH_SECURE_COOKIE` | `0` / `1` | `0` | Set to `1` for HTTPS session cookies. Enable only when accessing over HTTPS; TLS is configured separately. |
| `BOOKFETCH_DATA_DIR` | path | `/data` | Internal database and secrets directory. Keep `/data` for a standard installation; changing it requires coordinating mounts and settings. |

For the source enable flag, `0 → 1` means the bare image defaults to disabled, while the repository Compose and TrueNAS templates enable it. Quote environment values in YAML. Empty strings mean not configured.

### Repository Compose settings (.env)

These five settings are used by the repository's [compose.yaml](compose.yaml) to configure Docker; they are not application environment variables. They do not affect the standalone example above unless you explicitly add the corresponding substitutions. In TrueNAS YAML, set `ports` and `volumes` directly.

| Variable | Default | Description |
| --- | --- | --- |
| `BOOKFETCH_BIND_IP` | `127.0.0.1` | Host IP for publishing the web UI. |
| `BOOKFETCH_PORT` | `8788` | Host port. The internal container port remains 8788. |
| `BOOKFETCH_DATA_PATH` | `/mnt/NVME/BookFetch/data` | Host directory for `/data`. Set it to your actual path. |
| `BOOKFETCH_STORAGE_PATH` | `bookfetch-storage` | Named volume or host directory for `/storage`. Select download destinations in the UI. |
| `BOOKFETCH_EXPORT_PATH` | `bookfetch-export` | Named volume or host directory for `/bookorbit-drop`. Does not automatically enable export. |

OPDS catalogs, audio profiles, working folders and export templates are normally managed in the web interface. Do not put account tokens in Compose or share secrets in logs. See the [configuration guide](docs/user-guide.en.md#configuration) for examples and the effect of saved settings.

## BookOrbit integration

Mount a dedicated import directory at `/bookorbit-drop`, enable export in the container configuration and select the destinations in BookFetch settings. Both applications need appropriate filesystem permissions.

## Documentation

| Guide | What you will learn |
| --- | --- |
| [User guide](docs/user-guide.en.md) | First launch, accounts, sources, downloads and profiles |
| [Installation and configuration](docs/user-guide.en.md#configuration) | Environment, storage, permissions and HTTPS |
| [BookOrbit and export](docs/user-guide.en.md#bookorbit-and-export) | Export destinations and naming templates |
| [Updates and backups](docs/user-guide.en.md#updates-and-backups) | Safe upgrades and data protection |
| [FAQ and troubleshooting](docs/user-guide.en.md#troubleshooting) | Common errors and how to diagnose them |

[Technical documentation for contributors](docs/DEVELOPMENT.md) · [Development history](docs/DEVELOPMENT-HISTORY.md) · [Changelog](CHANGELOG.md) · [Release notes](docs/RELEASE-NOTES-2.1.0.md)

## Authors and licensing

Maintained by **NyxorLabs**. Thanks to the authors of predecessor projects and third-party contributions; see [authors and acknowledgements](AUTHORS.md).

The intended license for rights-cleared first-party code is [PolyForm Noncommercial 1.0.0](LICENSE). Third-party licenses remain unchanged. See [NOTICE](NOTICE.md), [third-party notices](THIRD_PARTY_LICENSES.md) and [licensing review](docs/LICENSING.md).

The source repository, stable release and 2.0.11 image are public. Outstanding rights and residual security risks are documented in the release notes. BookFetch is not affiliated with Yandex or Bookmate. Use only sources and content you are authorized to access and copy.
