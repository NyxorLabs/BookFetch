# RELEASE-003 — BookFetch 2.0.0

## Entry evidence

- RC.1 Server CI run 46795966624: test and publish successful.
- Published RC.1 digest: sha256:ab70f8fef5be48afdaece10a5bbe29c2d95b11117505d4fb7d1b6696fb347ca1.
- Catalog 1.0.3 run 46795966585: all three rendered storage configurations and alpha.37 to beta.1 upgrade passed.
- Operator checked all eight RC acceptance items and requested continuation: update, settings and authorization, history and files, electronic book, audiobook, export, restart, desktop/mobile UI. Operator-reported, not direct NAS logs.
- RC.1 audit recorded 10 critical, 382 high, 1239 medium, 571 low, 175 unknown findings. Under the existing Debian policy, 392 unfixed high/critical findings were deferred and zero findings were blocking. This is not a vulnerability-free image.

## Stable release scope

Only version identifiers and the previous-image regression baseline change. No feature or database schema change. Existing checks and the separate artifact-verified GHCR publication job remain mandatory. The exact published RC.1 image seeds the offline upgrade regression to the new candidate; all credentials and files are synthetic.

The stable image tag is 2.0.0. Publication must succeed before installation. No latest tag is added. Catalog 1.0.3 remains pinned to the tested beta.1 digest until the stable digest is available; a separate catalog-only commit will validate the stable pin and update package metadata.

## Remaining release steps

1. Confirm successful stable CI, publication receipt and digest.
2. Update the catalog to the published stable digest and rerun render and storage tests.
3. Back up the existing NAS application and update only its image tag; verify health and persistence.
4. Finalize upstream catalog metadata/icon and submit for official review only when appropriate. Source visibility remains private unless the owner explicitly decides otherwise. No official listing or legal clearance is claimed.

This commit does not create a GitHub Release, modify a live NAS, or submit a catalog pull request. The source and existing GHCR visibility are unchanged.
