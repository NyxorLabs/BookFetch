# TRUENAS-006 — submission preflight, catalog 1.0.5

RELEASE-004 Server CI [46809038096](https://github.com/NyxorLabs/BookFetch/actions/runs/46809038096) passed; publication skipped for the unchanged application version. Catalog 1.0.4 previously passed render/runtime CI. This step keeps the stable 2.0.0 digest and all existing storage and container settings.

## Upstream review

Reviewed the official [contribution guide](https://github.com/truenas/apps/blob/dce34e607be2b43c8b8c1085c5dd63f12b58fdbc/CONTRIBUTIONS.md) and metadata/port scripts at upstream revision dce34e607be2b43c8b8c1085c5dd63f12b58fdbc. Library 2.3.22 remains the latest listed non-v1 library at that revision. The catalog CI now uses that exact upstream revision, validates the catalog-wide default port map, and exercises the upstream metadata generator before the existing three render and runtime tests. The installer port schema uses the upstream-recognized minimum of 1; host default 8788 and internal port 8788 are unchanged. Any detected collision must be resolved before submission; the user's existing Custom App is unaffected.

The catalog README uses simple paragraphs and bold inline setup command rather than unsupported fenced code. Added the stable release notes link. The existing BookFetch mark was cropped into a square SVG at [docs/assets/bookfetch-catalog-icon.svg](assets/bookfetch-catalog-icon.svg); no new brand design. The tracked icon field remains empty until the reviewer supplies a real CDN URL. Metadata CI uses a syntactically valid but explicitly synthetic URL only in a temporary upstream checkout, retains generated preflight evidence, and restores the original metadata. No external URL availability or public source access is inferred. Do not copy the synthetic URL or generated preflight artifacts into a submission.

## Outstanding conditions

- Confirm CI at this revision and review generated metadata and port allocation.
- Ask upstream maintainers whether an application with a private source repository and intended noncommercial terms is eligible; establish distribution rights and provider permissions before sharing anything that requires them.
- Create the GitHub release draft separately. The stable notes are already available in the private repository.
- Prepare the real icon attachment for reviewer upload; use only the assigned CDN URL.
- Complete native storage acceptance where possible. Official catalog installation is not proven by a guided Custom App or Docker fixture.
- Search for duplicate upstream issues/PRs, open an issue before a draft PR, and disclose AI assistance in the upstream PR template. No public issue, fork, PR, source visibility change, or new image publication is performed here.

See [SUBMISSION](TRUENAS-SUBMISSION.md) for a draft discussion and PR checklist. This is a technical preflight, not official catalog acceptance.

## CI result

[Catalog run 46809932543](https://github.com/NyxorLabs/BookFetch/actions/runs/46809932543) passed the complete render job, including upstream port and metadata preflight plus all existing render and runtime tests. The metadata placeholder is still synthetic; real CDN assignment and upstream acceptance remain pending.
