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
