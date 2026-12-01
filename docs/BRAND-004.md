# BRAND-004 — internal rebranding (alpha.35)

Stage 1: canonical BOOKFETCH_* public configuration, legacy environment fallback, Compose fallback, CI naming and selected display/internal identifiers. Existing data directories, database, cookie, instance lock and update journal are deliberately retained for compatibility with the stopped preceding release. Do not manually rename them. Historical provenance and notices remain unchanged. Internal worker environment keys and persisted identifiers require a subsequent migration with explicit rollback and upgrade tests. The browser theme key is renamed; an old theme preference may reset. CI must pass before deployment. No GHCR publication or NAS migration.

## alpha.35.1 — configuration import collision

Run 46673326635 failed 56 of 110 server tests during initialization because the imported config module was shadowed by a local variable in OPDS catalogs(). Alias the module consistently as app_config in all seven consumers. No schema or persistent filename changes. Repeat complete CI before proceeding.

## alpha.35.2 — worker and transient identifiers

Run 46674449369 passed 110 server tests and all CI gates under the internal Debian risk policy. Rename worker-only audio limits, download resume, render cache and result-report environment keys to BOOKFETCH_*. These are transient parent/child contracts, not public settings; keep readers and writers on the same release, and strip stale legacy keys from child environments. Public configuration fallback remains unchanged. Rename outgoing application user agents and temporary export prefix; retain existing cache paths and record formats, database, session cookie, instance lock and update journal. Read the prior browser theme preference when the new key is absent. Correct the versioned export artifact name. Existing partial files are not bulk deleted. No live NAS upgrade or public publication.

## alpha.35.3 — fresh installation decision

Owner requested a clean TrueNAS Apps installation instead of legacy migration. Rename database, session cookie, instance lock and CLI recovery names together so new installations remain internally consistent. Refuse legacy data markers at startup and initialization without modifying their contents. No automatic migration, copying or deletion. New tests cover refusal of legacy directories. Public configuration fallback remains for now; no NAS changes or GHCR publication. Update recovery names changed in the same release rather than leaving the updater incompatible with the new database; the next stage reviews recovery and remaining legacy references.

## alpha.35.4 — remove legacy configuration compatibility

Run 46680575107 passed 112 server tests, updater tests, fresh TrueNAS-template smoke test and internal audit policy. Remove old environment fallback in server config and Compose, old browser theme fallback and the old image repository from updater validation. Internal workers read only the canonical keys. Retain the old data-marker refusal and historical attribution; legacy names in negative tests, ignore rules and provenance are intentional. Existing BookFetch schema upgrades, cache validation and provider authorization/security checks are not part of this rebranding cleanup. No migration or NAS changes; GHCR remains disabled.

## alpha.35.5 — final naming audit

Run 46682311197 passed 112 server tests, 5 updater tests and all internal CI gates. Rename the remaining audio export staging prefix and browser UI helper; correct export confirmation text. The new CI check scans all tracked regular UTF-8 files and filenames for retired brand spelling (case-insensitive, including separators) and the old browser UI identifier. Its reviewed exception manifest is metadata, not executable configuration, and lists exact existing lines and multiplicities for historical provenance, safety guards, ignore rules and negative tests; unexpected or stale exceptions fail CI. Non-text files fail closed until explicitly handled by a future policy. No changes to licensing, provider authorization, cache formats, audit risk policy or live NAS. Public publication remains disabled.
