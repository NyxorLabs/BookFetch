# TRUENAS-005 — stable catalog candidate 1.0.4

## Verified input

- Application: BookFetch 2.0.0.
- Published image: ghcr.io/nyxorlabs/bookfetch:2.0.0@sha256:3a8c08f4ab373e3ecd9772129b758f1b8db28dc6156c2ac468913abeb8ccecf3.
- Server CI: 46807240264, test 143208232117, publish 143209577665, all successful.
- 115 main server tests, offline RC.1 upgrade and second recreation passed.
- Operator reports existing TrueNAS Custom App health: API works, 2.0.0, database ready. No new full functional acceptance or native catalog installation is inferred from this report.

## Catalog changes

Package version 1.0.4, application version 2.0.0. Replace the prior beta.1 image pin consistently in the template values, anonymous pull gate and render checks. The default managed-storage smoke now upgrades from the exact published beta.1 digest (the prior catalog 1.0.3 image) to stable 2.0.0. Fresh mixed and all-Host-Path scenarios retain the existing checks. No change to ports, UID/GID, storage mappings, OAuth parameters, ACL handling, schema, application features, or public visibility.

## Acceptance

Catalog CI must verify anonymous image pull, upstream pinned rendering, non-root security controls, exact OAuth environment, all three storage configurations, database integrity and persistence on upgrade/recreation, writable mounts and unchanged external permissions. Tests use disposable Docker bind mounts, not real TrueNAS ZFS/middleware. No live NAS modification is made.

The previous application version remains unchanged in server/app.py; Server CI should skip publication. Stable image audit is not vulnerability-free: 392 deferred Debian HIGH/CRITICAL findings, zero blocking under the existing policy.

## Next steps

After successful CI, prepare the GitHub release and user documentation. Before submitting to the official community catalog, finalize metadata and icon URL, validate current upstream requirements and run native catalog installation acceptance if available. The catalog is not yet listed or accepted. The repository remains private until the owner explicitly approves a visibility change.

## CI result

Run [46808214428](https://github.com/NyxorLabs/BookFetch/actions/runs/46808214428) completed successfully: anonymous pull, pinned upstream renderer, three rendered storage configurations and runtime smoke tests passed. Server CI [46808214429](https://github.com/NyxorLabs/BookFetch/actions/runs/46808214429) passed; publication was skipped as expected for an unchanged application version. Native catalog installation and upstream acceptance remain unverified.
