# Nyxor BookFetch

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="server/bookfetch-logo-dark.svg">
  <img alt="BookFetch by NyxorLabs" src="server/bookfetch-logo-light.svg" width="560">
</picture>

**Find. Download. Deliver.**

Self-hosted server for organizing authorized book downloads and exporting EPUB, CBZ and audio results to your own storage. Includes a web interface, queue, pause/resume, OPDS browsing and configurable export paths. Not affiliated with Yandex or Bookmate.

**Stable application 2.0.0 — private source repository.** See SOURCE-MANIFEST.json for the original revision and Git blob hashes. The historical CLI is deliberately excluded. Distribution rights and provider authorization remain open review conditions. The MIT notice for the attributed search contribution is retained in server/LICENSE-yandex-book-api.txt. Historical provenance: Rennats/YaBooks_downloader and kettle017/RU_Bookmate_downloader.

## Stable 2.0.0 / Стабильная версия

- Published image: `ghcr.io/nyxorlabs/bookfetch:2.0.0` ([publication CI](https://github.com/NyxorLabs/BookFetch/actions/runs/46807240264)).
- Verified registry digest: `sha256:3a8c08f4ab373e3ecd9772129b758f1b8db28dc6156c2ac468913abeb8ccecf3`.
- [Installation and updates / Установка и обновление](docs/DEPLOY-002.md) · [Release notes / Примечания к выпуску](docs/RELEASE-004.md).
- [TrueNAS Custom App YAML](deploy/truenas.yaml). Community catalog candidate 1.0.4 passed Docker-based catalog CI; it is not an official store listing.
- Only use sources and content for which you have the required authorization. The stable version is a technical milestone, not a rights clearance or a vulnerability-free claim.

## Local development

Install Python 3.13, FFmpeg and the server test dependencies. Initialize a local Git repository and track the candidate files before running the isolated test (it uses git ls-files).

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-server-test.txt
.venv/bin/python scripts/check_server_boundary.py
docker compose build
```

Deployment: see [fresh installation instructions](docs/DEPLOY-002.md), [TrueNAS template](deploy/truenas.yaml) and [update recovery](docs/DEPLOY-001.md). The stable image referenced by the current templates has been tested and published. For a fresh Compose installation configure .env locally from .env.example, create writable host storage, and run docker compose up -d --no-build. Setup code: docker compose exec bookfetch python -m server.admin setup-code.

## Русский

BookFetch — сервер для разрешённых загрузок книг, аудиокниг и комиксов. Начиная с alpha.35.3 BookFetch устанавливается как новое приложение с собственной базой bookfetch.sqlite3 и cookie bookfetch_session. Старые каталоги данных YaBooks не поддерживаются; автоматической миграции нет. Подготовка отдельного репозитория не является подтверждением права на распространение кода или материалов. Стабильный образ 2.0.0 опубликован; перед обновлением существующего BookFetch создайте резервную копию. Инструкция новой установки — docs/DEPLOY-002.md.

## Licensing / Лицензия

The intended license for material whose rights have been cleared is [PolyForm Noncommercial License 1.0.0](LICENSE). This is a source-available, noncommercial project, not an OSI open-source release. See [NOTICE](NOTICE.md) for the licensing scope, [authors and acknowledgements](AUTHORS.md), [third-party notices](THIRD_PARTY_LICENSES.md), and [release clearance checklist](docs/LICENSING.md). Third-party MIT rights are unchanged. Owner-authorized versioned GHCR publishing is enabled; source visibility remains private and outstanding rights review conditions remain open.

Целевая лицензия для собственного кода с подтверждёнными правами — PolyForm Noncommercial 1.0.0. Сторонние лицензии сохраняются. Публикация версионных образов включена по решению владельца; репозиторий закрытый, правовые вопросы остаются открытыми.

## Development history

SEC-001 (alpha.34.5): exact runtime dependency inventory and Python known-vulnerability check in CI. See [SEC-001](docs/SEC-001.md). The imported SOURCE-MANIFEST.json describes the original import snapshot, not subsequent development commits. The private GHCR publishing gate remains disabled.

SEC-002 (alpha.34.11): verified Trivy binary, full image vulnerability report and HIGH/CRITICAL export gate. See [SEC-002](docs/SEC-002.md).

Alpha.34.7 refreshes the Debian base and removes unused runtime Python installation tooling after dependency checks; see SEC-002 for limitations.

SEC-003 (alpha.34.11): pinned runtime Python versions and base image digest; see [SEC-003](docs/SEC-003.md). Debian security updates remain live. Internal candidate exports may retain documented unfixed Debian risks; public publication remains prohibited.

Alpha.34.9 fixes the Docker build-context allowlist for the lock file.

Alpha.34.10 normalizes lock comparison and defers only unfixed Debian FFmpeg HIGH/CRITICAL findings; the full report remains visible and other blockers remain enforced. Public publication is disabled.

Alpha.35: canonical BOOKFETCH_* configuration with fallback to YABOOKS_*; canonical values take precedence, including explicit empty values. Persistent database, session cookie, instance lock and update journal names remain unchanged in this first compatibility stage. Do not rename those files manually. See [internal rebranding](docs/BRAND-004.md).

Alpha.35.1 fixes the configuration module name collision discovered by the isolated server tests.

Alpha.35.2 renames worker-only environment identifiers and transient export names, preserves the existing cache format and reads legacy browser theme preferences. Persistent database and update recovery migrations are deferred to later steps.

Alpha.35.3 switches to a fresh persistence namespace: bookfetch.sqlite3, bookfetch_session, .bookfetch-instance.lock, .bookfetch-update.json and bookfetch.sqlite3.pre-*.bak. Legacy data markers cause startup refusal; do not reuse an old data directory or rename its files. Install as a new TrueNAS app using separate storage. No automatic migration.

Alpha.35.4 accepts only BOOKFETCH_* configuration and BookFetch image references. Previous environment names and browser theme fallback are no longer supported. Use .env.example or the TrueNAS YAML for a fresh installation. Legacy data refusal and historical attribution are retained.

Alpha.35.5 completes the internal branding audit: the UI helper and audio export staging use BookFetch naming. CI checks tracked filenames and text for retired branding; only explicitly reviewed historical, attribution, refusal and negative-test references are allowed. Fresh installation remains mandatory; no legacy migration. See [branding audit](docs/BRAND-004.md).

Alpha.36: licensing evidence and distribution-notice packaging. The exact upstream PolyForm and MIT license texts were verified. CI captures installed notice files and Debian source package identifiers from the built runtime; the image includes project notices. See [LICENSING-001](docs/LICENSING.md). Unresolved provenance, rights, corresponding-source obligations and provider permissions still prevent public release; successful CI is not legal clearance.

Alpha.36.1: CI generates a dependency review from verified runtime evidence, preserving Python license declarations, Debian copyright-format license labels, source package/version groupings and FFmpeg build/license evidence. Heuristic review flags are not legal conclusions or approval. Public release remains disabled.

Alpha.36.2: frozen source-tree snapshots and targeted normalized-line comparison, plus CI provenance inventory of every tracked blob. Exact matching is evidence of identity, not of rights or independence. See [LICENSING-003](docs/LICENSING.md). Publication remains disabled.

Alpha.36.3: [release preparation and outstanding conditions](docs/RELEASE.md). CI records an internal release-readiness packet bound to the exact commit, image ID and evidence hashes. The exported private image archive includes its SHA-256 sidecar. Passing CI does not authorize public source or binary redistribution.

Alpha.37: owner-controlled versioned GHCR publishing is available via manual Server CI dispatch. Both publication and owner-review confirmations are required; the publishing job reuses the tested archive, verifies its checksum, commit and image identity, and records the pulled registry digest. Ordinary pushes and pull requests do not publish. See [GHCR publication](docs/PUBLISH.md). The owner handles distribution rights and the remaining release conditions; evidence reports do not certify legal or security clearance.

TRUENAS-001 (development milestone alpha.38): draft [TrueNAS Community catalog package](catalog/ix-dev/community/bookfetch) for the published alpha.37 image, with ixVolume defaults and independent Host Path choices. See [catalog preparation](docs/TRUENAS-001.md). This is not yet a store entry.

Alpha.39 (AUTH-003): manual OAuth opens an authorization tab directly from the user gesture, with copy/open fallback, modal instructions and explicit container configuration diagnostics. A registered operator-owned OAuth client with the required provider permission is mandatory. See [AUTH-003](docs/AUTH-003.md). The catalog package continues to pin the published alpha.37 until a new image is tested and published.

RELEASE-002: automatic GHCR publication is enabled for new application versions on successful main-branch CI; same-version pushes and pull requests do not publish. Existing tags are not intentionally overwritten, and manual dispatch remains available. See [publishing policy](docs/PUBLISH.md). No automatic NAS upgrade.

Alpha.39.1: explicit operator-configured historical OAuth client compatibility for the manual browser mode only. No default identifier, no change to automatic callback or device-code restrictions, and no change to state validation. Actual provider permission and interoperability remain unverified. See [AUTH-003](docs/AUTH-003.md).

Alpha.39.2: use the provider-selected registered redirect for the explicitly configured historical client in manual mode, with exact client-specific HTTPS origin validation and unchanged state checks. See [AUTH-003](docs/AUTH-003.md). Live provider compatibility remains unverified.

Alpha.39.3: match the observed provider-selected manual callback path and query for the explicitly configured historical client, keeping strict origin and state validation. Regression tests use only synthetic credentials. See [AUTH-003](docs/AUTH-003.md).

Alpha.40 (UI-001): shared desktop header with account menu and theme selector, responsive bottom navigation on mobile, revised download/search card surfaces, status counters and settings navigation, and unified OAuth dialog styling. Existing APIs, data schema, authorization and download logic are unchanged. See [UI-001](docs/UI-001.md).

Alpha.40.1 (UI-002): compact source status, separate search/link blocks, collapsed search explanation, lower queue counters and independent job cards on mobile, clearer sub-0.1% size change labels. Existing actions, permission confirmation, themes, navigation and data are unchanged. See [UI-002](docs/UI-002.md).

TRUENAS-004 (milestone alpha.41): catalog package 1.0.2 pins the published alpha.40.1 image and exposes optional OAuth configuration, with default empty values. CI exercises default ixVolume, mixed and Host Path layouts and an upgrade from the earlier published image. See [TRUENAS-004](docs/TRUENAS-004.md). No new application image is built for the catalog version bump.

Beta.1 (STAB-001): freeze application features and run an offline container-to-container upgrade regression from the published alpha.40.1 digest. Tests cover administrator and reader accounts, sessions, settings, synthetic token and integration key, paused/completed jobs, local EPUB file integrity and export persistence. See [BETA-001](docs/BETA-001.md). The catalog is pinned to alpha.40.1 until the beta image is published and separately validated.

RC.1 (STAB-002): release candidate after operator acceptance of all 13 beta.1 checks. No functional or schema changes. The mandatory offline upgrade test now starts from published beta.1. Catalog package 1.0.3 separately pins the tested beta.1 digest until the release candidate is published and accepted. See [RC-001](docs/RC-001.md).

Release 2.0.0: stable application version following successful RC.1 CI and operator acceptance. Publication is conditional on successful CI, including the offline upgrade regression from the published RC.1 digest. See [RELEASE-003](docs/RELEASE-003.md). The TrueNAS catalog remains a development candidate until the stable digest is published and catalog validation completes.

TRUENAS-005: catalog candidate 1.0.4 pins the published stable 2.0.0 image by digest. The stable Server CI and publication succeeded, and the operator reported API 2.0.0 with database ready on the existing TrueNAS Custom App. See [TRUENAS-005](docs/TRUENAS-005.md) for catalog validation scope and outstanding submission requirements.

RELEASE-004: stable release notes and refreshed installation guidance; catalog 1.0.4 CI passed. See [RELEASE-004](docs/RELEASE-004.md). A GitHub Release draft is a separate maintainer action; no new application version or registry publication is triggered by these notes.

TRUENAS-006: catalog candidate 1.0.5 prepares upstream metadata and port validation, with the original BookFetch logo mark as a square submission asset. See [TRUENAS-006](docs/TRUENAS-006.md). No runtime change or official catalog submission.
