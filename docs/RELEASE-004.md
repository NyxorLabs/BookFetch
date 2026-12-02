# BookFetch 2.0.0 — stable release notes

First stable application milestone after alpha, beta.1 and RC.1. The source repository was private during preparation and became public on 2026-12-02. The owner-authorized versioned container image is published; no change to registry or source visibility is included in this documentation milestone.

## Features

- Self-hosted web interface with desktop/mobile navigation, themes, administrator and reader accounts.
- Authorized source search and OPDS browsing; queue, pause/resume, series handling and history.
- EPUB/CBZ and audio handling, configurable audio profiles and optional export to BookOrbit-compatible storage.
- Fresh-install configuration, persistent storage, non-root container and configurable bind paths.

Use only sources, credentials and content you are authorized to access and copy. No affiliation with the provider is implied.

## Installation

- Image: `ghcr.io/nyxorlabs/bookfetch:2.0.0`
- Verified digest: `sha256:3a8c08f4ab373e3ecd9772129b758f1b8db28dc6156c2ac468913abeb8ccecf3`
- [Installation and upgrade guide](DEPLOY-002.md) / [TrueNAS YAML](../deploy/truenas.yaml)
- [Community catalog candidate 1.0.6](../catalog/ix-dev/community/bookfetch) — not yet an official listing.

No automatic migration from the predecessor application. Use separate storage for fresh installs. Back up existing BookFetch data before changing image versions. At the initial release no latest tag was published; RELEASE-006 adds a separate stable-only alias without changing the versioned image. See [PUBLISH](PUBLISH.md).

## Evidence

| Check | Result |
| --- | --- |
| [Stable application CI and publication](https://github.com/NyxorLabs/BookFetch/actions/runs/46807240264) | Passed, 115 main server tests |
| Offline RC.1 upgrade and second recreation | Passed with synthetic data |
| [Catalog 1.0.4 CI](https://github.com/NyxorLabs/BookFetch/actions/runs/46808214428) | Passed anonymous pull, render and runtime smoke |
| [Same-version Server CI](https://github.com/NyxorLabs/BookFetch/actions/runs/46808214429) | Passed, publication skipped |
| [Existing TrueNAS Custom App](TRUENAS-009.md) | Operator terminal evidence: healthy, exact stable digest and revision, SQLite quick_check ok, three writable mount access checks; operator confirmed all eight functional checks |
| [Catalog 1.0.5 CI](https://github.com/NyxorLabs/BookFetch/actions/runs/46809932543) | Passed upstream port and metadata preflight with synthetic icon URL |
| [DOCS-004 Server CI](https://github.com/NyxorLabs/BookFetch/actions/runs/46852775432) | Passed after screenshot integration |
| [Standalone installation examples](https://github.com/NyxorLabs/BookFetch/actions/runs/46852775316) | Passed all three published-image scenarios |
| [Catalog 1.0.6 CI](https://github.com/NyxorLabs/BookFetch/actions/runs/46918740400) | Passed upstream library hash, metadata, port and three Docker runtime scenarios |
| [Stable latest alias](https://github.com/NyxorLabs/BookFetch/actions/runs/46926213511) | Verified same manifest digest as 2.0.0 |
| [TrueNAS app request #6794](https://github.com/truenas/apps/issues/6794) | Submitted; maintainer response pending |
| Native TrueNAS catalog install / upstream approval | Not yet verified |

The published image was built from commit `d0626cbc8be4e6920c8b6f0fa335434b755d3f21`. The initial 1.0.4 catalog candidate was pinned at `7e613f9aae06032effe0ea8cc2fa22e08e859a6d`. These are distinct revisions; catalog-only and documentation commits do not replace the image tag.

## Known limitations and licensing

The stable image has zero blocking vulnerabilities under the existing CI policy, but 392 unfixed Debian HIGH/CRITICAL findings were deferred. This is not a vulnerability-free release. Stable Custom App technical and functional acceptance on the real NAS is complete based on operator evidence. Native catalog installation remains open. Distribution rights, provider permissions and applicable third-party source/notice obligations remain subject to owner review. See [SEC-002](SEC-002.md), [LICENSING](LICENSING.md) and [RELEASE](RELEASE.md).

## Maintainer release checklist

- [x] Confirm stable image and digest.
- [x] Confirm catalog candidate CI.
- [x] Prepare stable notes and installation guide.
- [x] Verify final documentation and installation examples CI.
- [x] Prepare [user-facing release draft](RELEASE-NOTES-2.0.0.md) and [changelog](../CHANGELOG.md).
- [x] Create GitHub Release draft for `v2.0.0` using the user-facing release draft; explicitly select the published image source revision.
- [x] Verify draft target matches published image source; draft ID 466336902, repository private.
- [x] Review Git history secret audit: run 46898511826, zero unexpected findings after exact false-positive classification.
- [x] Owner approved publication and retention of Git history; release published and source repository public on 2026-12-02. See [PUBLIC-001](PUBLIC-001.md) for verified security settings.
- [ ] Finalize metadata and validate native catalog installation before upstream submission.
