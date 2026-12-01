# TRUENAS-001 — catalog candidate (development milestone alpha.38)

The first catalog package is maintained separately from the runtime release. Its app version is 1.0.0 and upstream image version is 2.0.0-alpha.37, pinned to the digest verified in publication run 46695711067. No new container build, tag or publication is required for this step.

The source directory is catalog/ix-dev/community/bookfetch. It is intended to be copied into ix-dev/community/bookfetch in a fork of truenas/apps when ready. The current reference revision of the upstream catalog is 1bb1ae9cd93149e77b4c59627253fdd3b7c850dd; base library 2.3.22. The definition uses the official rendering API rather than a hard-coded internal mount path. The catalog-managed volumes are data, storage and export, with independent Host Path options. The default runtime identity is 568:568; a user can set another permitted UID/GID such as 568:3000 for shared export. The permission helper is used only for ixVolume, with non-recursive root permission changes; Host Path owners must configure ACLs themselves.

The separate TrueNAS catalog workflow checks anonymous image pull, uses the pinned catalog source and official renderer to render three test configurations (all managed, mixed, all external), and asserts image identity, mount mapping, permissions isolation, port, user, read-only root and portal. The upstream validation container is selected by the upstream tooling; its mutable tag is not pinned in this draft. Render-only checks are not a full deployment or a full catalog metadata validation.

Next stage: alpha.38.1 tests container startup and fresh database with rendered configurations, then real NAS testing. The official contribution guide notes that pre-merge installation on TrueNAS is not straightforward; no custom-catalog support is assumed. The YAML install fallback remains separate. Do not manually create or modify the hidden system datasets.

Remaining before submission: verify public source access and license suitability with maintainers, replace blank icon with CDN URL after supplying the project artwork, generate library hash and item metadata with upstream tools, review complete schema and reserved port conflicts, update app version/image to the tested beta, test deployment and open a PR in community. Do not treat this private draft as an accepted store entry. No PR or upstream issue has been opened. No live NAS changes.

Reference: https://github.com/truenas/apps/blob/1bb1ae9cd93149e77b4c59627253fdd3b7c850dd/CONTRIBUTIONS.md
