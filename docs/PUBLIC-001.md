# PUBLIC-001 — pre-publication preparation

## Verified state before this change

Repository NyxorLabs/BookFetch is private. Main was 778bcfc58ee98696cdabb375bfddb60290104789. Draft release ID 466336902 has tag name v2.0.0 and target d0626cbc8be4e6920c8b6f0fa335434b755d3f21, matching the successful stable image build. The Git tag was not created yet. Server CI 46854916480 and installation examples 46854916537 passed. Issues are enabled; Discussions and Wiki are disabled. The repository metadata response did not expose secret scanning or private vulnerability reporting status. No settings have been changed.

The intended PolyForm Noncommercial license, authors and notices exist; unresolved rights and binary distribution conditions are documented in LICENSING.md and RELEASE.md. The owner previously elected to handle legal review independently. This document does not establish legal clearance.

## Added preparation

- Bilingual SECURITY.md, CONTRIBUTING.md, bug and feature request forms, and pull request checklist.
- A separate history audit workflow uses the upstream Gitleaks image pinned by digest, a full-depth checkout, read-only repository mount, no container networking and fully redacted scanner output. Scanner output is not uploaded or printed; CI reports only status. Both reachable Git patches and the current checkout are scanned. No blanket allowlist is introduced.

Gitleaks documentation: https://github.com/gitleaks/gitleaks ; image versions: https://github.com/gitleaks/gitleaks/pkgs/container/gitleaks/versions

## Before changing visibility

- [x] Review the history audit result. A clean result means no configured-rule findings, not proof that no secrets exist. Review any findings privately, rotate real exposed credentials and assess history cleanup before release. Never paste secrets into a public report.
- [ ] Manually inspect personal details in historical documents, screenshots, commit author metadata and repository settings. Automated secret detection is not a personal-data or OCR audit. The workflow does not cover deleted/unreachable objects, forks, private local clones, Actions artifacts or external services.
- [ ] Review existing internal documents and any artifacts for information inappropriate for public access; preserve required notices and provenance. Deleting a tracked file does not erase its history.
- [ ] Owner review of rights, provider permissions, license scope, corresponding source/notice obligations and residual security findings for the exact published image.
- [ ] Check repository Settings for private vulnerability reporting and secret scanning/push protection availability. Enable appropriate protections where available. Decide whether Discussions are needed. Do not assume all features are available on a private repository.
- [ ] Owner review of the draft release and explicit decision on visibility. Keep repository private and release draft until that decision.
- [ ] Native TrueNAS catalog installation and upstream eligibility/acceptance remain separate.

No application version, image, NAS deployment, tag, repository visibility or Git history rewrite is included in this change.

## PUBLIC-002 — reviewed false positives

Owner's independent local scan and CI both detected possible secrets. The local scan reported 18 findings per mode: 15 Git blob identifiers in provenance-snapshots.json, two Git blob identifiers in SOURCE-MANIFEST.json and one synthetic test token in tests/test_server.py used with mocked HTTP transport. All 18 historical locations and current lines were checked, with identical matched lines. No actual credential was identified among these findings. The scanner still runs its original rules; the report classifier accepts only the documented exact rule, file, line and original commit, or an unchanged current line verified against that historical commit. Duplicate findings and any other matches fail CI. Reports remain temporary and private. No history rewrite is warranted for these findings. The repeat CI passed; broader personal-data, rights and security settings checks remain open.

### PUBLIC-002 CI follow-up

Run 46898291449 failed because both scanner commands exited 1 rather than the configured detection status 23. The initial local scan succeeded under root; the hosted runner owns the private report directory. The likely problem is a write permission mismatch with the container user after dropping capabilities. Run the scanner using the hosted runner UID/GID and a writable temporary HOME. The scanner still has no network, a read-only repository mount, all capabilities dropped and private temporary reports. A repeat run is needed to verify the diagnosis; no raw scanner logs are exposed.


### PUBLIC-002 verified result

Run 46898511826 scanned 50 reachable commits and two local refs. Both Git and directory scans reported 18 raw findings, 18 reviewed false positives and zero unexpected findings. Server CI 46898511789 passed. This is limited to the configured scanner rules and reachable history, not a general guarantee of absence of secrets.

## PUBLIC-003 — privacy review

At the reviewed revision b9f0208454d5724a3ef845f04ecaa2f8c4840e7d, the 50 reachable commits contain two distinct non-noreply author/committer addresses. All 50 have at least one such address. The owner must decide whether to retain this public authorship metadata. Enabling GitHub email privacy for future commits does not change existing objects. A history rewrite would change source commit identities, including the stable image's recorded source revision and exact reviewed Gitleaks references. Do not rewrite or publish without an explicit decision.

33 current documentation/configuration files were screened for private IPv4 addresses, known personal domains, email addresses and deployment paths. No private IP addresses, personal domains or email addresses were found in this subset. Example NAS paths are present and documented as configurable. This was a targeted pattern review, not exhaustive historical content review.

All 13 screenshot Git blob identifiers match the prepared original cropped screenshot archive. The visible application content does not show browser addresses, desktop taskbars, DevTools, credential values or private account identities other than the generic admin login. Sample book titles/covers, container paths and settings are visible. Owner approval of public use and applicable artwork rights remain necessary. PNG metadata inspection found ICC profiles only in these files.

The supplementary privacy inventory scans reachable unique UTF-8 Git blobs and commit author/committer metadata, reporting candidate categories and counts only in CI. It is advisory: false positives in test fixtures, example paths and third-party notices are expected. It does not inspect binary content, determine personal identity, or replace manual review. For a private local review, run python3 scripts/public_privacy_review.py --locations from a full checkout; optionally add --term for locally known private strings. Keep the report private. No history or settings have been changed.

### Owner decision and PUBLIC-003 CI result

The owner explicitly approved retaining existing commit author/committer addresses and history. Direct inspection of all 51 commits at a9cd47d591b6ce3dfa9615a8747b4c87e2625d63 identified one maintainer email and the GitHub system address noreply@github.com. The previous count of two non-noreply addresses included this system address incorrectly; the inventory now recognizes it. No history rewrite is requested. This decision covers commit metadata only; it is not authorization to change visibility or a clearance of other release conditions.

History audit run 46903139357 passed: 18 reviewed false positives and zero unexpected findings in both modes. The privacy inventory inspected 494 unique UTF-8 blobs and skipped 13 binary blobs. It flagged 165 host-path, 42 email, 55 private IPv4 and 24 URL-userinfo category matches (one line may match multiple categories). These are candidates, not confirmed exposures. Historical text review is still required; report locations can be inspected privately using the local inventory command. No repository visibility, release state, image or NAS changes.

## PUBLIC-005 / PUBLIC-006 — public release and security settings

The owner approved retaining Git history, commit author metadata, local test addresses and example NAS paths, accepted the documented residual image security risks, confirmed distribution authorization and explicitly authorized public release. The repository became public on 2026-12-02 and the existing draft release ID 466336902 was published at 15:34:03 UTC. Tag v2.0.0 resolves to d0626cbc8be4e6920c8b6f0fa335434b755d3f21, matching the stable image source. This records the owner's decision, not an independent legal opinion or a guarantee of security. Historical privacy candidates were reviewed by category; the historical path review was not exhaustive. Earlier private-state descriptions above are historical.

Owner CLI verification confirmed Issues, Discussions, Dependabot alerts, read-only default Actions permissions, secret scanning, push protection and private vulnerability reporting. Wiki is disabled. Active ruleset Protect main (28579451) prevents deletion and non-fast-forward updates of the main branch; direct fast-forward commits remain permitted. Dependabot security updates, non-provider secret patterns and validity checks were reported disabled. No automatic dependency update policy change or branch history rewrite is included. The initial Dependabot graph update failed; SEC-004 addresses manifest compatibility. Native TrueNAS catalog admission remains separate.

## SEC-005 — exact reviewed fixture relocation

UI-004 added tests above the previously reviewed synthetic mock token. History audit 46931281404 reported 18/18 reviewed Git findings and 17/18 reviewed directory findings. Comparing the original reviewed historical line 1289 with the current tests/test_server.py at 98ecc530a9fba6e3aaaee1fffb2df4828eb0be7c found one byte-identical line, at 1325. The directory classifier now permits only this explicit relocated position, the same rule and exact original line bytes; the former position, changed bytes and duplicate findings fail. Historical classification remains unchanged. Added regression tests and bounded retries for the earlier transient scanner-image pull EOF. No scanner rule disabled, no application version or image change. New audit result pending.

SEC-005 verified: history audit 46931914494 reported 18 reviewed false positives and zero unexpected findings in both Git and directory modes. Server CI 46931914631 passed the lightweight route; full tests and publishing were skipped. No application image changed.
