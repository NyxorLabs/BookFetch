# BETA-001 — stabilization and release candidate testing

Application version 2.0.0-beta.1. No new application features or schema migration are introduced. Alpha.40.1 UI and manual OAuth were verified by the operator on TrueNAS; TRUENAS-004 catalog package 1.0.2 passed all three simulated storage scenarios, including upgrade alpha.37 to alpha.40.1.

## New mandatory CI regression

The previous published alpha.40.1 image is pulled by exact digest. Two versions run sequentially in disposable containers with no external networking, UID/GID 568:3000, read-only root filesystem and three empty writable bind-mounted fixtures. Seed the previous image using actual localhost HTTP requests: one-time admin setup, admin and reader login, profile and audio limits, storage configuration, synthetic token, integration key and paused/completed jobs. Construct a tiny original EPUB locally and export it through the API. A pending-provider job is explicitly completed using queue helpers; no live provider download is involved.

Replace the previous container with the exact candidate image, then recreate the candidate once more. Check database integrity, both logins and existing session, access restrictions, configuration equality, synthetic token file mode, integration-key scope, persisted queue status, downloaded and exported file hashes, idempotent export and pause/resume. Assert logout revokes the session. All test credentials are disposable, no user data is used. Cleanup removes only the CI containers and newly created temporary fixtures.

Existing unit, syntax, storage, offline media-processing, security and provenance gates remain in force. The new smoke test does not verify a real provider, actual browser rendering or ZFS ACL middleware.

## On-target acceptance after successful beta publication

- Back up BookFetch data and record current image tag; stop the app for a consistent backup. Keep existing ixVolumes and environment.
- Update the existing Custom App to beta.1; verify health, account, saved token, queue and files.
- Test authorized electronic book and audiobook downloads, pause/resume, restart during a resumable job, export and BookOrbit import, OPDS browsing with an authorized source, desktop/mobile navigation and both themes.
- Check settings and users after restart. Do not send tokens, account passwords or complete callback URLs.
- Record failures for a targeted beta fix. No automatic stable promotion. Catalog 1.0.2 remains pinned to alpha.40.1 until beta publication and catalog retest. Official catalog submission, metadata/icon and owner review remain pending.

## Acceptance result

Server CI run 46792521443 completed successfully, including the offline upgrade regression and image publication. The operator marked all 13 on-target checklist items complete in the conversation. These are operator-reported results, not independently captured NAS logs. No defect requiring beta.2 was reported. Catalog validation run 46791524019 passed for the preceding alpha.40.1 package. Proceed to RC-001 without adding features.
