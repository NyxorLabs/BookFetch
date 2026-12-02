# TRUENAS-004 — catalog milestone alpha.41

Package version 1.0.2; application image version 2.0.0-alpha.40.1. The published digest is sha256:430aa1bf03c3a965b1ce27e82c057ae6971f5dd3224c52e5cee094fc0a971a4f, confirmed by Server CI publication job 142959756518. This is a catalog-only milestone; no alpha.41 image or application schema change.

## Configuration

The installation form exposes optional OAuth Client ID, Client Secret (private/masked field), and Callback URL. All default to empty. The renderer also defaults missing fields to empty for compatibility with prior saved values. Disabling the Yandex integration blanks all OAuth environment variables. A client must be permitted for the intended use; the provider controls actual permissions and redirect registration. Manual sign-in does not require a secret; automatic callback requires appropriate registered configuration. Never put access tokens in catalog values. Private fields mask UI input, not administrator access to container configuration. The rendered CI artifacts contain only synthetic configuration.

Storage defaults remain native ixVolume for data, storage and export. Each can independently use Host Path; the permission helper only touches managed roots and preserves external permissions. Default UID/GID 568:568; mixed storage fixture tests 568:3000. Existing installed Custom App is unchanged.

## Verification

The CI runner uses the previously pinned upstream renderer and checks anonymous pull of the exact published digest. Three scenarios: default managed storage (including upgrade from alpha.37), mixed storage with synthetic manual OAuth configuration, all Host Path with synthetic callback configuration. Render checks assert exact env values and no OAuth env in the permission helper. Runtime checks assert health, database integrity and persistence, file markers, OAuth readiness without contacting the provider, external permissions and inode preservation across recreation. A real upgrade is exercised with disposable bind mounts, not TrueNAS ZFS/middleware.

The package remains a draft, not an official store listing. Final icon URL, metadata validation and upstream review are pending. CI does not prove native middleware form handling or real provider authorization. On-target tests already reported by the operator were for the installed Custom App, not this catalog package.
