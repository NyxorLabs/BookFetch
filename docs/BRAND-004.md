# BRAND-004 — internal rebranding (alpha.35)

Stage 1: canonical BOOKFETCH_* public configuration, legacy environment fallback, Compose fallback, CI naming and selected display/internal identifiers. Existing data directories, database, cookie, instance lock and update journal are deliberately retained for compatibility with the stopped preceding release. Do not manually rename them. Historical provenance and notices remain unchanged. Internal worker environment keys and persisted identifiers require a subsequent migration with explicit rollback and upgrade tests. The browser theme key is renamed; an old theme preference may reset. CI must pass before deployment. No GHCR publication or NAS migration.

## alpha.35.1 — configuration import collision

Run 46673326635 failed 56 of 110 server tests during initialization because the imported config module was shadowed by a local variable in OPDS catalogs(). Alias the module consistently as app_config in all seven consumers. No schema or persistent filename changes. Repeat complete CI before proceeding.
