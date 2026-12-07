# BookFetch user guide

[Русский](user-guide.md) · [Home](../README.en.md)

BookFetch manages authorized ebook, audiobook and comic downloads on your own server. Open the web UI in a desktop or mobile browser.

## Installation

**Docker Compose:** follow the [standalone example](../README.en.md#docker-compose). Use Linux/amd64, Docker with Compose, a free host port and enough disk space for sources, temporary files and results.

**TrueNAS SCALE 25.10+ (Custom App / YAML):** create three fresh dedicated datasets for data, storage and export. In Apps → Discover → Install via YAML, paste the [template](../deploy/truenas.yaml). Change the host paths and port as needed. Grant UID 568 and GID 3000 appropriate write and traverse access through Permissions/ACL. Never recursively change an existing library's permissions. Save the app. The official catalog package is not published yet. See the [proposed native catalog installation guide](truenas-catalog.en.md) for the distinct catalog defaults.

Choose a [standalone Compose example](../deploy/examples/README.md) for a standard installation, OPDS-only use or BookOrbit export.

## First launch

1. Confirm the container is running (`docker compose ps` for Compose).
2. In an interactive terminal, run `docker compose exec bookfetch python -m server.admin setup-code`. In TrueNAS, open the app container's Shell and run `python -m server.admin setup-code`.
3. Open the web UI (default host port 8788 for standalone/Custom App; 30652 for the proposed catalog package), enter the one-time setup code and choose an administrator password. The code expires after 15 minutes. Keep it private.
4. Sign in as `admin`. Configure storage and then authorized sources.

Open Users (Пользователи) in the navigation to create separate reader accounts instead of sharing the administrator password. Accounts share the queue, files, sources and settings; they are not isolated libraries. Only the administrator manages users. Passwords must contain 6–128 characters, an uppercase and lowercase Latin letter, a digit and a special character from `!@#$%^&*-_`. Prefer a longer unique password. Version 2.1 supports RU and EN on setup, sign-in or the workspace header; the selection persists in the browser. Earlier 2.0 versions use Russian labels.

![User management](screenshots/desktop-users.png)


## Configuration

### Environment

See the [complete environment reference](../README.en.md#environment-variables). Keep the internal data directory at `/data`. Quote YAML values such as `"0"`, `"1"` and `""`. After changing environment, recreate the container with `docker compose up -d --no-build` or TrueNAS Edit → Save. Do not delete volumes or data.

For OPDS-only use:

```yaml
environment:
  BOOKFETCH_YANDEX_ENABLED: "0"
  BOOKFETCH_EXPORT_ENABLED: "0"
  BOOKFETCH_OPDS_CATALOGS: "[]"
  BOOKFETCH_SECURE_COOKIE: "0"
```

Example initial OPDS catalog (placeholder address):

```yaml
environment:
  BOOKFETCH_OPDS_CATALOGS: '[{"id":"my-library","name":"My library","url":"https://books.example.org/opds"}]'
```

After the catalog list is initialized, edit it in Settings → OPDS instead of changing the environment value. The export flag supplies the initial EPUB export destination; saved storage settings take precedence. Audio export has a separate destination.

### Storage

| Container path | Purpose |
| --- | --- |
| `/data` | Database, settings, credentials and default working/results location |
| `/storage` | Mounted storage that can be selected for working and output files |
| `/bookorbit-drop` | Separate library export destination |

Open Settings → Storage (Настройки → Хранение) and select directories for temporary files, EPUB, audio and CBZ. The default for all four roles is `/data/results`. Mounting `/storage` does not automatically move downloads there. Save your changes; existing completed files are not moved automatically. Choose paths inside the container, not NAS host paths. Additional explicit mounts can be selected in the UI. Keep export separate from working and output directories.

![Example storage configuration](screenshots/desktop-storage.png)


### Network and HTTPS

The standalone Compose example binds to 127.0.0.1. For access from other devices, bind to a trusted LAN address or use an HTTPS reverse proxy. Never expose plain HTTP directly to the internet. Set `BOOKFETCH_SECURE_COOKIE: "1"` only when accessing via HTTPS; this does not enable TLS itself. Leave it at `"0"` for HTTP.

## Sources

**OPDS:** in Settings → OPDS, add a unique ID, display name and HTTPS catalog URL. OPDS 1 and 2, anonymous access, Basic, Bearer and API Key authentication are supported. If the provider offers search, use its OpenSearch description or a search template containing `{searchTerms}`. Save, test the connection and select the catalog on the add-books page. Use authorized publicly routable HTTPS endpoints on port 443; private/local addresses and redirects may not be supported. Do not disable network security checks.

![Adding an OPDS catalog](screenshots/desktop-opds.png)


**Yandex Books:** enable the source, configure a registered OAuth client you are permitted to use, then open Settings → Yandex Books (Яндекс Книги). Follow the on-screen authorization instructions. Client Secret and Callback URL are needed only for flows that require them; leave them empty for manual browser sign-in. Never share tokens or complete authorization URLs. Content availability depends on provider permissions.

![Account settings](screenshots/desktop-account.png)


**Direct link:** add an authorized HTTPS URL for an EPUB or CBZ file on the add-books page. URLs must satisfy the application's network restrictions.

![Adding a direct link](screenshots/desktop-direct-link.png)


## Downloads and profiles

Find a book, select the format and add it to the queue. Supported series can be added in batches. The Downloads page (Загрузки) shows progress and actions to pause, resume, cancel, retry and retrieve completed files. Resume depends on the retained cache and source availability.

![Book discovery](screenshots/desktop-add-books.png)


![Queue and completed jobs](screenshots/desktop-downloads.png)


Settings → Profiles (Профили) contains EPUB/CBZ presets and audio profiles for M4A, MP3 and M4B. Choose original quality and no forced bitrate if conversion is unnecessary. Fixed bitrate and VBR are mutually exclusive. Transcoding cannot improve source quality. Settings → Audio limits (Ограничения аудио) controls sizes, reserved free space, processing time and workers. Increase concurrency gradually.

![Download profiles](screenshots/desktop-profiles.png)


![Example audio limits](screenshots/desktop-audio-limits.png)


## BookOrbit and export

1. Mount a dedicated EPUB import directory at `/bookorbit-drop`. Grant BookFetch write access and BookOrbit the access it needs.
2. In Settings → Export (Экспорт), select this container path for EPUB and a separate audio destination, such as a mounted audiobook library.
3. Select a directory layout or a template. Supported placeholders: `{author}`, `{series}`, `{number}`, `{title}`, `{book}`. For audio, for example, `{author}/{series}/{book}`. Check the preview.
4. Use the export action on a completed job, then follow BookOrbit's import or library-scan workflow.

EPUB export copies the file. Audio export supports completed audio jobs; CBZ export is not supported. Existing destination files are not overwritten automatically. Keep export separate from download directories.

![Example export settings](screenshots/desktop-export.png)


## Mobile interface

The navigation moves to the bottom on narrow displays. Use the same browser address on your phone over a trusted network or HTTPS. The following views were captured with browser mobile emulation.

<p align="center">
  <img src="screenshots/mobile-add-books.png" alt="Add books" width="230">
  <img src="screenshots/mobile-downloads.png" alt="Downloads" width="230">
  <img src="screenshots/mobile-system.png" alt="System status" width="230">
</p>

[Full screenshot gallery](screenshots/README.md).

## Updates and backups

In Docker Compose or Portainer you can select the `latest` image tag to retrieve the latest stable version on the next manual pull. The tag itself does not restart containers or update data automatically. Retain the previous explicit version and a backup for controlled rollback. The TrueNAS catalog uses a specific version.

Before updating, stop the app and back up the entire `/data` directory, including SQLite companion files, configuration and working/output files in other mounts. Restrict access to backups because they may contain credentials. For Compose, change the image tag, run `docker compose pull` and `docker compose up -d --no-build`. For TrueNAS, edit only the image tag, save and start. Check login, sources, history and files afterward.

Do not use `docker compose down -v`. Do not run an older image against a potentially migrated database without a compatible backup. If recovery is needed, stop the container, preserve the current state separately, and restore a matching image, configuration and backup. Automatic migration from the predecessor app is not supported.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Cannot open the web UI | Container status, host port, bind address, firewall and reverse proxy |
| Cannot sign in | Password and whether secure cookies match HTTP/HTTPS access |
| OAuth unavailable | Source flag, authorized Client ID and whether the container was recreated after changes |
| OPDS unavailable | HTTPS, URL, DNS, authentication; 401 indicates authorization trouble and 302 indicates a redirect |
| Folder not writable | Mount, UID/GID, ACL and free disk space. Do not use chmod 777 on the library. |
| Export unavailable | Completed job, separate destination for the format and write permissions |
| Environment does not change catalog | Saved OPDS and export settings are managed through the UI after initialization |

Open `http://localhost:8788/api/v1/health` (adjust host and port). Expected: status `ok`, the version of the installed image (stable 2.1.0) and database `ready`. For Compose, use `docker compose logs --tail=100 bookfetch`; TrueNAS provides app Logs. Remove secrets, authorization headers and personal paths before sharing diagnostics.

Forgotten administrator password: run `python -m server.admin set-password` in the container's interactive shell, or `docker compose exec bookfetch python -m server.admin set-password` in Compose. Previous sessions are revoked.

For reproducible problems, provide the BookFetch version, platform, steps and a sanitized log excerpt to the maintainer.
