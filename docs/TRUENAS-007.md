# TRUENAS-007 — public submission preparation, candidate 1.0.6

BookFetch 2.0.0 was publicly released on 2026-12-02. SEC-004 completed successfully: Server CI 46917390794, dependency graph update 46917409452 and history audit 46917390519. The stable image tag and digest are unchanged.

Reviewed upstream master at 501501e1ecc060e5fad77fda5f779ad646af2394. The latest numbered 2.x library listed there is 2.3.22, with library hash 9e1c926d174eeac7c158a956a7aa3e2d87b01c2e99c733dd500f388468e95213. Searches of upstream issues and pull requests for BookFetch returned zero results on 2026-12-02. This is a point-in-time duplicate check, not an assurance that no other contributor is working on the app.

The candidate changes only its changelog URL to the public stable GitHub release and increments the internal catalog metadata version to 1.0.6. The catalog workflow now pins the reviewed upstream revision and uses its official metadata generator with --lib-version 2.3.22 --no-bump. The workflow checks the generated library hash against upstream hashes.yaml and the recorded hash, verifies the application and candidate versions, and retains preflight metadata. The real CDN icon is still missing; the temporary syntactic placeholder is not suitable for submission. Default port, storage, user/group, image and runtime settings are unchanged. Existing three-scenario rendering and runtime smoke remain required.

The [submission draft](TRUENAS-SUBMISSION.md) now reflects the public repository, noncommercial license and actual tested scope. The official contribution guide asks contributors to discuss additions via issues before a draft PR. The official PR template requests AI disclosure and assets for reviewer CDN upload. The noncommercial license is source-available, not OSI open source; ask maintainers about eligibility rather than assuming it. The upstream issue, fork and PR are not created by this change.

Pending: CI for 1.0.6, owner approval of the external issue, upstream feedback, reviewer CDN asset assignment, native TrueNAS catalog installation and actual catalog acceptance. Do not copy generated metadata or the synthetic URL into an upstream submission. No new application image, release tag or production NAS changes.

## Verified result and submitted issue

Catalog CI [46918740400](https://github.com/NyxorLabs/BookFetch/actions/runs/46918740400), Server CI 46918740154 and history audit 46918740144 passed. The owner submitted [TrueNAS Apps issue #6794](https://github.com/truenas/apps/issues/6794). It was open with zero comments at the 2026-12-02 check. Upstream eligibility and feedback, real CDN assets, native catalog installation and actual acceptance remain pending. The published stable alias does not change the versioned catalog image.
