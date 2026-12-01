# BookFetch

BookFetch is a self-hosted application for organizing authorized book downloads and exporting EPUB, CBZ and audio files.

Use a new empty data location for the initial installation. The app creates its SQLite database there. Open the Web UI and obtain the one-time setup code through the app container's interactive shell using:

```bash
python -m server.admin setup-code
```

Store credentials only in the application, not in catalog values. The default storage is TrueNAS-managed ixVolume. For important data or integration with other apps, select an existing dedicated Host Path and configure writable permissions before installation. The permission helper only initializes managed ixVolume roots; it does not change host path permissions.

Do not expose HTTP directly to the internet. Use a trusted network or HTTPS reverse proxy. Export is disabled by default.

Development package: metadata, icon CDN URL and on-target testing remain pending. Not an official catalog entry.
