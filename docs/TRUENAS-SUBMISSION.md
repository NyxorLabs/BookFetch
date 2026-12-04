# TrueNAS Community submission preparation

## Submitted request

[TrueNAS Apps issue #6794](https://github.com/truenas/apps/issues/6794) was opened by NyxorLabs on 2026-12-02. The request was closed as not planned on 2026-12-02; the maintainer explained that the Russian-only UI prevents support and verification. The bilingual RC has since passed CI and operator acceptance on TrueNAS/Android. Stable 2.1.0 container publication and latest promotion are confirmed by Server CI 47081426540. Internal candidate 1.0.7 targets that verified digest and passed updated catalog CI 47085200672. Native catalog installation remains unverified. License eligibility and additional upstream requirements remain unresolved; no new upstream PR has been submitted.

## COMMUNITY-001 — upstream acceptance and submission preflight (2026-12-03)

The [maintainer response on issue #6794](https://github.com/truenas/apps/issues/6794#issuecomment-7385510984) explicitly invites an app-addition PR under `ix-dev/community`. English UI and source integrations are accepted; the maintainer requires versioned image tags pinned by digest, with subsequent updates handled by Renovate. PolyForm Noncommercial eligibility has not been explicitly answered. Retain the license and disclose it in the PR; do not claim approval of the license.

- Stable app: [v2.1.0](https://github.com/NyxorLabs/BookFetch/releases/tag/v2.1.0); published source revision `db601f38c0031bb39492e63285b50b1d1db9c49f`.
- Image: `ghcr.io/nyxorlabs/bookfetch:2.1.0@sha256:5af89d1e2342dd6b4f541b4ec2ffd65ef999c87d9f9d2477c43b4e6454229f82`. Previous catalog CI 47085200672 passed a credential-free pull and three rendered runtime scenarios.
- Publication protection: `scripts/registry_retry.py` checks for existing tags, fails closed if the remote state is unknown, and verifies rather than pushes an existing version. Both registry publication workflows use the same concurrency group. Do not manually overwrite or delete published tags.
- Reviewed upstream [CONTRIBUTIONS.md](https://github.com/truenas/apps/blob/2444eef7558750dfe51d7c16fbb43bb861b52fa7/CONTRIBUTIONS.md) and [PR template](https://github.com/truenas/apps/blob/2444eef7558750dfe51d7c16fbb43bb861b52fa7/.github/PULL_REQUEST_TEMPLATE/app_addition.md). Upstream master at review: `2444eef7558750dfe51d7c16fbb43bb861b52fa7`. Latest renderer library remains 2.3.22; upstream hash matches previous preflight. Refresh the pinned renderer in catalog CI and revalidate the candidate; the new run is not yet a pass.
- Internal candidate stays at 1.0.7. For the first upstream PR, set catalog package `version: 1.0.0` per upstream guidance, retain `app_version: "2.1.0"`, and run upstream validation against that exact submission. Only copy the app definition under `ix-dev/community/bookfetch`; do not commit generated library/render outputs or internal documentation. Use the actual addition date when known.
- [Icon](https://github.com/NyxorLabs/BookFetch/blob/1b199cc640417a11072c03af7399c1fa11bd0d99/docs/assets/bookfetch-catalog-icon.svg) is a square 512×512 SVG. Link it or a reviewed PNG rendition in the draft PR; the reviewer provides the CDN URL. Do not submit a fabricated CDN address. Screenshots are optional in the upstream template; existing public gallery is 2.0.0. The English 2.1.0 browser artifact is temporary and should be reviewed before publishing.
- No BookFetch PR was found in the upstream PR search at this review. A NyxorLabs/apps fork was not found. Create the fork from upstream master, prepare a dedicated branch and open a draft PR after reviewing the diff. The draft must disclose AI assistance, reference #6794 and accurately report the test scope. Native catalog installation remains unverified, as distinguished from the accepted Custom App and rendered Docker tests.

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

## Follow-up to #6794 — prepared, not posted

Thank you for the feedback. We addressed the Russian-only UI limitation in BookFetch 2.1.0, now published as a stable container. The web interface supports English and Russian throughout setup, sign-in, discovery, OPDS, downloads, user management, settings and OAuth. Reviewers can select EN on setup or sign-in, or in the workspace header. The preference persists in the browser.

- Source and documentation: https://github.com/NyxorLabs/BookFetch/blob/main/README.en.md
- Release notes: https://github.com/NyxorLabs/BookFetch/blob/main/docs/RELEASE-NOTES-2.1.0.md
- Published image: `ghcr.io/nyxorlabs/bookfetch:2.1.0@sha256:5af89d1e2342dd6b4f541b4ec2ffd65ef999c87d9f9d2477c43b4e6454229f82`
- English/Russian desktop and mobile Chromium tests: https://github.com/NyxorLabs/BookFetch/actions/runs/47081426540
- Updated catalog candidate and managed/mixed/external storage tests: https://github.com/NyxorLabs/BookFetch/actions/runs/47085200672

The owner also completed the release candidate acceptance checks on a TrueNAS Custom App and Android. Native catalog installation has not yet been verified. The project still uses the previously disclosed PolyForm Noncommercial license for applicable first-party material; independently licensed components retain their terms. Would you be willing to reconsider the app's eligibility now that English is supported, and let us know whether the license or any other requirements would prevent a draft app-addition PR?

Thank you for your time.

### Evidence and remaining work

Installation examples 47085105954, catalog candidate 47085200672, Server CI 47085200682 and history audit 47085200788 all passed. Catalog logs explicitly confirm bilingual setup for all three storage configurations and persistence across a 2.0.0-to-2.1.0 upgrade. Actual browser screenshot artifact: https://github.com/NyxorLabs/BookFetch/actions/runs/47081426540/artifacts/15705902886 (temporary; GitHub authentication may be required). No permanent English gallery has yet been published or visually reviewed here. The app metadata uses the existing placeholder only in a temporary preflight; a real CDN icon and upstream eligibility/PR review remain open. No upstream comment has been submitted in this step. GitHub Release v2.1.0 should target the published source revision db601f38c0031bb39492e63285b50b1d1db9c49f, not the later documentation/catalog commit. The available connector does not create releases; owner can use GitHub's release editor.

## PR #6809 review corrections — internal preflight

Review requested changes on 2026-12-04. Reworked all eight catalog files against BookOrbit, Audiobookshelf, Komga and Nexbooks patterns at upstream revision 2444eef7558750dfe51d7c16fbb43bb861b52fa7. Standard metadata ordering, README, questions sections, explicit environment declarations, named constants, test-value formatting and standard permission helper calls. The library skips host paths without opt-in auto permissions and ACL-enabled mounts; do not claim that the helper modifies nonempty data. Preserve three required mounts, UID/GID, read-only root, fixed image digest and port. Add user environment configuration and disabled-provider render regression. Internal candidate version 1.0.8; initial upstream package remains 1.0.0. Run internal preflight before transferring to the existing draft PR. Native TrueNAS tests, official CI approval, CDN icon and license decision remain open.

Review preflight follow-up: run 47363696868 failed during upstream metadata generation because the catalog README used an H2 and fenced code block. TrueNAS permits only the title and a, b, br, em, i, p, strong elements. Replace those unsupported elements with bold text and paragraphs, retaining setup instructions. Rendering/runtime checks were skipped by the failed run; rerun required. The server scope check and Git history security audit passed; no server changes or publication.

## Review preflight 2 — official requirements

Run 47364922940 passed after fixing README markup: metadata, port allocation, three storage layouts, disabled-provider render, update 2.0.0 to 2.1.0, bilingual setup and persistence. Audit 47364922913 passed; server scope succeeded without running unchanged runtime tests. Further source-level review of upstream CONTRIBUTIONS.md and workflows at 2444eef7558750dfe51d7c16fbb43bb861b52fa7 exposed two gaps: Apps Test Suite checks committed generated item.yaml and metadata freshness, and upstream ci.py starts containers on fresh runners without custom directory initialization. Add the mirrored item.yaml with empty icon_url pending real CDN asset, remove single-use constants as specified in CONTRIBUTIONS.md, and make Host Path test values self-initializing using create_host_path/auto_permissions only in disposable fixtures. The actual installation form does not expose or enable Host Path auto_permissions. Keep the existing stricter opt-out/persistence regression by rendering separately with both switches false, including existing sentinel metadata checks. Add independent upstream-preflight matrix using unmodified ci.py on clean runners, official check_metadata.py, port_validation.py, dev catalog validator, repository lint and LF checks. The local temporary validation checkout uses a synthetic CDN URL in app.yaml and item.yaml only; it is not committed to either public repo or submitted. Internal candidate 1.0.9. Final CDN URL, official PR validation, native catalog install and reviewer/license decision still pending; do not transfer until new gates complete.

Preflight run 47366309764: all three original upstream ci.py runtime tests passed on fresh paths, as did strict host opt-out and persistence regressions, metadata freshness and port validation. The dev validator stopped at git ls-files inside /workspace (exit 128; stderr captured by validator, so exact Git diagnostic was not shown). The official upstream workflow explicitly configures Git safe.directory; replicate that scoped setup for /workspace in our disposable validator container, print Git checkout diagnostics before invoking the unchanged validator, and run upstream lint independently even if validation fails. No candidate file changes, no version bump, no runtime changes. Repeat validation and lint still required. A non-fatal existing Python SyntaxWarning in dashboard.py was logged; no runtime failure.

Preflight run 47367447682: official metadata freshness, port validation, dev catalog validator, flake8, actionlint, mixed/host original runtime tests and strict functional regression all passed. Basic runtime failed before rendering, when prepare_libs.py tried to replace the generated base_v2_3_22 library after the validator ran in the same checkout (PermissionError 13). The upstream PR runs these workflows on separate runners; our combined preflight reused a checkout. Isolate the original ci.py runtime step in a separate clean runner-owned clone of the exact same temporary candidate commit, created before metadata or container validation; assert matching commits, clean status and no generated library directory. No chmod, chown, sudo execution of ci.py or suppressed validation. Candidate 1.0.9 unchanged; rerun required before transfer to PR #6809.

## Final review audit — current upstream snapshot

All four catalog jobs passed in run 47368691896, including the unmodified upstream runtime matrix, official dev validator, metadata freshness and lint. Security audit 47368691938 passed; Server CI scope 47368691847 passed with runtime unchanged. Re-read current CONTRIBUTIONS.md and recent accepted PRs #6796, #6797, #6791, #6787, #6790 and #6781, plus BookOrbit, Audiobookshelf, Komga, Parson, Nexbooks, CBZForge and other comparable templates. Upstream master advanced six commits from 2444eef7558750dfe51d7c16fbb43bb861b52fa7 to 1ad32b384faae1912609d080d4d83a4ac818f9e4, with metadata generator changes; latest library is still 2.3.22. See docs/TRUENAS-REVIEW-CHECKLIST.md for evidence and decisions. Shorten README to the catalog's brief description and upstream setup link; detailed setup remains in the English guide and PR description. Internal candidate 1.0.10; update preflight to current upstream and run official checks with initial catalog version 1.0.0 and exact nine-file diff. Do not copy temporary icon values into PR. New CI pending, no changes to upstream PR, runtime or license.

Final style alignment (internal 1.0.11): prior CI 47371451670 passed all four jobs, including exact initial version and nine-file diff. Current upstream 20b85f1a7436afed50b482b1053f1f7bc79dd143 adds Muxarr on 30651; choose 30652 based on previous allocator output and confirm current allocation before adding app. Copy BookOrbit Networks and Additional Storage blocks, explicitly protect BOOKFETCH_DATA_DIR against conflicting additional env, test optional managed and read-only mounts, render SMB/NFS, network aliases, secure cookies and nonpublished ports. Existing fixed listener, secure container, three required mounts and published digest remain unchanged. No native SMB/NFS/ACL acceptance or CDN approval claimed. Repeat all preflight gates before updating PR #6809.
