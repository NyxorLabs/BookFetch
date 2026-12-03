# TrueNAS Community submission preparation

## Submitted request

[TrueNAS Apps issue #6794](https://github.com/truenas/apps/issues/6794) was opened by NyxorLabs on 2026-12-02. The request was closed as not planned on 2026-12-02; the maintainer explained that the Russian-only UI prevents support and verification. The bilingual RC has since passed CI and operator acceptance on TrueNAS/Android. Stable 2.1.0 container publication and latest promotion are confirmed by Server CI 47081426540. Internal candidate 1.0.7 now targets that verified digest; updated catalog CI and native installation remain pending. License eligibility and additional upstream requirements remain unresolved; no new upstream PR has been submitted.

## Original prepared issue draft (for reference)

Title: BookFetch — Community catalog eligibility and app addition

Hello TrueNAS maintainers,

I maintain [BookFetch](https://github.com/NyxorLabs/BookFetch), a self-hosted web application for organizing authorized book downloads from configured sources and exporting EPUB, CBZ and audio files. It supports OPDS, download queues, audio profiles and optional export to other library applications.

- Upstream: https://github.com/NyxorLabs/BookFetch
- Stable release: https://github.com/NyxorLabs/BookFetch/releases/tag/v2.0.0
- Documentation: https://github.com/NyxorLabs/BookFetch/blob/main/docs/user-guide.en.md
- License: https://github.com/NyxorLabs/BookFetch/blob/main/LICENSE (PolyForm Noncommercial 1.0.0 for the applicable first-party material; independently licensed components retain their terms; see NOTICE.md).
- Container: ghcr.io/nyxorlabs/bookfetch:2.0.0
- Platform: Linux/amd64; TrueNAS SCALE 25.10.0 or later is the catalog candidate's minimum.
- Candidate: https://github.com/NyxorLabs/BookFetch/tree/main/catalog/ix-dev/community/bookfetch

The source repository and stable release are public. The container runs as a non-root user and has separate persistent data, storage and export locations. The candidate has passed prior Docker-based rendering and runtime checks for managed, mixed and external storage. A Custom App installation is operational, but a native catalog installation has not yet been verified. The UI is currently Russian; English documentation is available.

The project uses a noncommercial, source-available license rather than an OSI open-source license. Is this licensing model eligible for the Community train? Are there any additional requirements concerning authorized source integrations or image update policy before we submit a draft app-addition PR?

Development and catalog preparation involved AI assistance. I will disclose this in the PR and follow the required testing and reviewer feedback.

Thank you for your guidance.

## PR preparation checklist (not posted)

- [x] Search upstream issues and PRs for BookFetch: both searches returned zero matches on 2026-12-02; repeat immediately before posting.
- [x] Prior discussion issue opened: [#6794](https://github.com/truenas/apps/issues/6794).
- [ ] Maintainer feedback, including license and source-integration eligibility.
- [x] Public upstream repository, documentation, release and intended license links.
- [x] AI assistance used; disclose in upstream PR.
- [x] Application 2.0.0; exact published image digest recorded in RELEASE-004.
- [x] Prior catalog tests: all managed, mixed and all external storage.
- [x] Prior 1.0.5 port and metadata preflight passed.
- [x] Candidate 1.0.6 preflight with upstream library synchronization and metadata hash verification: [CI 46918740400](https://github.com/NyxorLabs/BookFetch/actions/runs/46918740400).
- [x] Existing stable Custom App technical diagnostics and all eight operator-reported functional checks recorded in [TRUENAS-009](TRUENAS-009.md).
- [ ] Native catalog installation remains unverified; do not equate Custom App diagnostics with catalog acceptance.
- [x] Square logo and gallery prepared: [icon](assets/bookfetch-catalog-icon.svg), [screenshots](screenshots/README.md).
- [ ] Supply reviewer with logo attachment or link; obtain real CDN link and rerun full validation; no synthetic URL.
- [ ] Copy only the app definition into the upstream fork's ix-dev/community directory, excluding generated library/render outputs and internal review documents.
- [ ] Set initial upstream package version in agreement with maintainers; the internal candidate numbering is not necessarily the initial store version.
- [ ] Review upstream automated update policy and digest handling.
- [x] Owner submitted the app request externally; no credentials or private deployment information in the submitted text.
- [ ] Review any future PR before posting.

Upstream references: https://github.com/truenas/apps/blob/master/CONTRIBUTIONS.md and https://github.com/truenas/apps/blob/master/.github/PULL_REQUEST_TEMPLATE/app_addition.md.

The owner has authorized public distribution of BookFetch itself. Upstream eligibility, review and acceptance are not implied. The actual submitted request is linked above; the prepared text is retained for reference.
