# Licensing review checklist

- [x] Select PolyForm Noncommercial 1.0.0 as intended first-party licensing terms.
- [x] Include official unmodified text and third-party MIT notice.
- [x] Document historical predecessors and current maintainer.
- [ ] Review remaining source-level provenance and applicable author permissions.
- [ ] Identify actual copyright holders and establish precise license scope.
- [ ] Produce dependency license inventory and verify binary distribution obligations.
- [ ] Confirm provider permissions and public release eligibility.
- [ ] Review then explicitly enable GHCR publishing.
- [ ] Change repository visibility only by owner decision.

Noncommercial is source-available rather than OSI open source. License text includes exceptions for specified organizations. Do not treat this private staging snapshot as authorization to distribute any uncleared material.

SEC-001 adds automated dependency inventory and Python advisory screening; the checklist items remain open until the evidence is reviewed and remaining OS/binary obligations are covered.


## LICENSING-001 — alpha.36 (2026-12-01)

Rechecked GitHub metadata and complete default-branch file trees: the two historical predecessor repositories still lack detected repository-wide licenses and conventional license/notice files. The first predecessor revision is f103eee609710f0cb849563b7a28026da38bea28; the second is 5ac1f259ab51a9d536e96046902aaa9253547480. This is not a full copyright-history review. The MIT search project at ef50f1b723668388d09d3598620e85c8d0577164 has MIT metadata and its LICENSE matches the bundled notice exactly (Git blob e861556dbce078358855a29aa057806e0d6a999e). The intended first-party license matches the official PolyForm 1.0.0 tagged text exactly (Git blob 5ecc88cfc4b1cff608ed640efe913c9dd97935c3).

### Evidence and remaining release gates

| Item | Status |
| --- | --- |
| PolyForm text | Exact match, scope still limited to authorized first-party material |
| MIT notice | Exact upstream match, retain in all distributions |
| Prior project rights | Open: identify any protected material retained or adapted and obtain permissions where necessary |
| Runtime Python notices | Automated evidence, manual review pending |
| Debian and FFmpeg | Automated notice and source-version evidence, exact corresponding source and redistribution obligations unresolved |
| Provider permissions | Open; code licensing does not authorize access, copying or redistribution of books |
| Public source / GHCR | Disabled; owner decision after rights and security review |

CI must preserve the project notices in the image, collect notice bytes from the same runtime as the dependency inventory, record source package identifiers, and verify coverage and hashes. Missing notices and ambiguous license declarations remain review items, not permission to publish. The private evidence archive is not the final distribution notice bundle or corresponding source archive. Do not apply PolyForm terms to independently licensed third-party components. No new copyright grant is asserted for uncleared code. No public release or NAS changes.

References: https://polyformproject.org/licenses/noncommercial/1.0.0 ; https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository ; https://ffmpeg.org/legal.html

## alpha.36.1 — dependency review register

Run 46687206278 passed: 29 Python distributions and 292 Debian binary packages all have captured notices, 270 unique notice contents, 26 common-license files and one interpreter notice. All mandatory CI gates passed; 393 unfixed Debian HIGH/CRITICAL findings remain deferred for private builds only. This confirms collection, not substantive legal compliance.

Generate license-review.json and license-review.md from the same verified evidence. Preserve Python License-Expression, legacy declarations and classifiers separately. Extract DEP-5 License field labels only from recognizable machine-readable copyright files; preserve the original notice hashes. Group Debian binaries by exact source package and version and flag possible source obligations without asserting the legal license of the whole package. Flag FFmpeg GPL/nonfree configuration indicators and retain the actual license/build text. Every row is pending manual review. Do not equate missing flags with clearance. Source archives, patches, build scripts, native wheel components and base-image obligations remain open. No publication or NAS changes.

Reference: https://packaging.python.org/en/latest/specifications/core-metadata/ ; https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/ ; https://ffmpeg.org/legal.html

## alpha.36.2 — LICENSING-003: source provenance

Run 46688878446 passed all mandatory internal checks; 29 Python distributions, 292 Debian binaries, 209 distinct Debian source versions and 270 unique notice contents. Review flagged 180 package rows with possible copyleft/source obligations, 57 unstructured copyright notices and 9 Python packages without modern license expressions. FFmpeg has --enable-gpl, without --enable-nonfree or --enable-version3. All legal review remains pending.

Frozen Git tree snapshots in provenance-snapshots.json record complete blob listings at named revisions: BookFetch alpha.36.1 (77 files), original import source (125), first predecessor (12), earliest predecessor (4), MIT API project (47). Across all 77 BookFetch baseline blobs, 16 match the import source, none match either historical predecessor, and the MIT notice matches the API project's LICENSE. The import manifest has 43 same-path matching hashes, 2 matching hashes at different paths, and 14 unmatched entries; the latter are not verified as direct import copies. Do not equate a changed hash with original authorship.

The recorded targeted comparison in provenance-comparison.json covers six server modules against ten Python files across the two historical predecessors (60 file pairs), trimming whitespace and omitting blank and full-line comment lines. No runs of at least four normalized lines with first four totaling at least 80 characters were found. This is not a full history review, semantic clone analysis, clean-room certification or copyright opinion. Existing source inspection and adapted concepts remain relevant; rights to protected material must be established separately.

CI creates source-provenance.json for every tracked Git blob in the current revision, including exact matches against frozen trees, changes relative to the audited baseline, and import-manifest hash correspondence. New and changed files remain pending review. CI checks the recorded scope but does not fetch or recompare predecessor source text. The evidence does not grant permission, including for provider APIs; no public publication, rights or security gate changes, or NAS changes.

## alpha.36.3 — LICENSING-004: distribution preparation

Run 46690847976 passed the internal CI and source-provenance checks (81 tracked blobs; 16 exact matches with the import source, one MIT notice match, zero full-file matches with either historical predecessor; 14 import-manifest entries remain unmatched). The recorded 60-pair comparison found zero runs at the stated threshold. Neither result establishes copyright ownership or grants permissions.

The technical licensing evidence collection and documentation track culminates in [RELEASE.md](RELEASE.md). CI emits release-readiness.json and release-readiness.md with exact commit, image identity, SHA-256 evidence hashes, inventory coverage, residual security counts and explicit open release conditions. The image archive includes a checksum sidecar. Publication is still hard-disabled; a successful internal build cannot be interpreted as legal clearance. The technical milestones do not close any outstanding rights, provider, corresponding-source, security or owner-approval conditions above.

## alpha.37 — owner decision

Run 46692422463 passed all internal tests and generated the release-readiness evidence. The owner will handle legal matters and has elected to proceed with publication preparation. Automated collection remains enabled and reports continue to identify unresolved conditions. The new manual publication job requires the owner to confirm authorization and residual risk acceptance; it is not legal clearance. See [PUBLISH](PUBLISH.md). No repository visibility change is made by CI.
