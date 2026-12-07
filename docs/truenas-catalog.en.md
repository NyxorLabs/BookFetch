# BookFetch — TrueNAS Community catalog

[Русский](truenas-catalog.md) · [User guide](user-guide.en.md)

**Status:** proposed catalog package, not yet published or validated by native TrueNAS installation. These instructions describe the candidate for TrueNAS SCALE 25.10+. For the existing Custom App / YAML method use the [user guide](user-guide.en.md#installation).

## Installation from the catalog (after acceptance)

Select BookFetch in Apps → Discover Apps. Choose a WebUI port (default 30652), user and group (default 568:568), and three storage locations. Prefer new dedicated ixVolumes. The application data contains the SQLite database, password verifiers, settings and credentials; keep it private to the application and trusted administrators. Never share it as a public library.

New empty managed application-data volumes receive owner/group and mode 0700 through the standard permissions helper: ordinary POSIX access is limited to the owner, not members of the apps group. Other managed empty volumes receive ownership without forcing a mode. Existing nonempty directories are not modified by the helper, so previously broad permissions are not repaired automatically. For Host Paths or ACL-enabled volumes, configure equivalent private access in TrueNAS; verify ownership, effective ACLs and backups without recursively changing an existing library. Mode 0700 alone does not isolate other processes with the same UID and access to the dataset, or privileged administrators. Use dedicated storage and a dedicated UID where appropriate.

## First launch

Open the BookFetch container shell and run `python -m server.admin setup-code`. Open the WebUI on the configured port, enter the one-time setup code (15 minutes), and set an administrator password. Keep the code private.

## Storage

- `/data`: private database, credentials, settings and initial working/results locations.
- `/storage`: optional selectable working/results location, mounted separately.
- `/bookorbit-drop`: separate export destination; grant BookOrbit appropriate access to the shared export path.

All three mounts are configured at installation. The export option is off by default; enabling it supplies the initial EPUB export destination, while saved storage settings take precedence. Audio export has a separate destination. Select paths inside the container in Settings → Storage; mounting a volume does not move existing downloads.

Use a trusted LAN or HTTPS reverse proxy. Restrict published host IPs where appropriate. See the [user guide](user-guide.en.md) for application settings and authorized sources.
