# TrueNAS Community submission preparation (private draft)

## Proposed issue (not posted)

Title: BookFetch — eligibility for the Community catalog

BookFetch 2.0.0 is a self-hosted application for organizing authorized book downloads and exporting EPUB, CBZ and audio files. It has a published GHCR image, runs as a non-root user and uses three independent persistent storage locations. A community catalog definition has passed Docker-based render and runtime tests. The application source repository is currently private; the intended first-party license is PolyForm Noncommercial 1.0.0, subject to outstanding rights review. Before opening an app addition PR, could maintainers clarify whether this source availability and licensing model would be acceptable, and what public documentation/source links would be required? We will only proceed when the distribution conditions are resolved.

## PR preparation checklist (not posted)

- [ ] Prior discussion issue and maintainer feedback.
- [x] AI assistance used; disclose in upstream PR.
- [ ] Upstream source, documentation and license links accessible to reviewers as required.
- [x] Application 2.0.0; exact published image digest recorded in RELEASE-004.
- [x] Prior catalog tests: all managed, mixed and all external storage.
- [ ] Current metadata and port preflight successful.
- [ ] Native installation status accurately reported; do not claim a catalog install from Custom App tests.
- [ ] Attach the square SVG logo (or a converted PNG if requested) for reviewer upload.
- [ ] Obtain real CDN link and rerun full validation; no synthetic URL.
- [ ] Copy only the app definition into the upstream fork's ix-dev/community directory, excluding generated library/render outputs and internal review documents.
- [ ] Set initial upstream package version in agreement with maintainers; the internal candidate numbering is not necessarily the initial store version.
- [ ] Review upstream automated update policy and digest handling.
- [ ] Owner review before public submission; no credentials, private links or logs containing secrets.

Upstream references: https://github.com/truenas/apps/blob/master/CONTRIBUTIONS.md and https://github.com/truenas/apps/blob/master/.github/PULL_REQUEST_TEMPLATE/app_addition.md.
