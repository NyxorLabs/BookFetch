# TrueNAS app-addition review checklist

Audit date: 2026-12-04. This is a BookFetch internal checklist, not a claim of maintainer approval.

## Evidence

- [Current CONTRIBUTIONS.md](https://github.com/truenas/apps/blob/1ad32b384faae1912609d080d4d83a4ac818f9e4/CONTRIBUTIONS.md)
- [Library 2.3.22](https://github.com/truenas/apps/tree/1ad32b384faae1912609d080d4d83a4ac818f9e4/library/2.3.22)
- [Metadata generator](https://github.com/truenas/apps/blob/1ad32b384faae1912609d080d4d83a4ac818f9e4/.github/scripts/generate_metadata.py)
- [Metadata freshness check](https://github.com/truenas/apps/blob/1ad32b384faae1912609d080d4d83a4ac818f9e4/.github/scripts/check_metadata.py)
- [Port validation](https://github.com/truenas/apps/blob/1ad32b384faae1912609d080d4d83a4ac818f9e4/.github/scripts/port_validation.py)
- [App Test Suite](https://github.com/truenas/apps/blob/1ad32b384faae1912609d080d4d83a4ac818f9e4/.github/workflows/app-test-suite.yaml)
- [Dev validation](https://github.com/truenas/apps/blob/1ad32b384faae1912609d080d4d83a4ac818f9e4/.github/workflows/dev_apps_validate.yml)
- [Lint workflow](https://github.com/truenas/apps/blob/1ad32b384faae1912609d080d4d83a4ac818f9e4/.github/workflows/python-lint.yaml)
- [BookOrbit](https://github.com/truenas/apps/tree/1ad32b384faae1912609d080d4d83a4ac818f9e4/ix-dev/community/bookorbit), [Audiobookshelf](https://github.com/truenas/apps/tree/1ad32b384faae1912609d080d4d83a4ac818f9e4/ix-dev/community/audiobookshelf), [Komga](https://github.com/truenas/apps/tree/1ad32b384faae1912609d080d4d83a4ac818f9e4/ix-dev/community/komga), [Nexbooks](https://github.com/truenas/apps/tree/1ad32b384faae1912609d080d4d83a4ac818f9e4/ix-dev/community/nexbooks), [Parson](https://github.com/truenas/apps/tree/1ad32b384faae1912609d080d4d83a4ac818f9e4/ix-dev/community/parson), [CBZForge](https://github.com/truenas/apps/tree/1ad32b384faae1912609d080d4d83a4ac818f9e4/ix-dev/community/cbzforge).
- Recent merged additions: [WatchZit #6796](https://github.com/truenas/apps/pull/6796), [Parson #6797](https://github.com/truenas/apps/pull/6797), [Termalin #6791](https://github.com/truenas/apps/pull/6791), [PassZit #6787](https://github.com/truenas/apps/pull/6787), [BackupZit #6790](https://github.com/truenas/apps/pull/6790), [tspages #6781](https://github.com/truenas/apps/pull/6781).
- [BookFetch invitation in #6794](https://github.com/truenas/apps/issues/6794#issuecomment-7385510984) accepts English UI, user-configured provider accounts and immutable version/digest pins. License not explicitly addressed.

The current base is 1ad32b384faae1912609d080d4d83a4ac818f9e4; the previous successful preflight used 2444eef7558750dfe51d7c16fbb43bb861b52fa7. Current master is six commits ahead, with changes to the metadata generator. The newest library remains 2.3.22. Previous green run: [47368691896](https://github.com/NyxorLabs/BookFetch/actions/runs/47368691896).

## Before every upstream submission

- Confirm live PR head/base, current upstream master and latest library. Review changes in upstream validation before reusing prior results.
- Read contribution guide, app-addition template and accepted implementations; check the actual review comments, not only CI.
- Use only the community app directory. Expect nine files for this app (README, app, item, ix_values, questions, compose and three test values). Do not commit copied libraries or rendered Compose.
- Initial public catalog version 1.0.0; internal candidate versions are not upstream release numbers. Test the actual submission version.
- Generate metadata using upstream tools, verify byte-level freshness, category, app version, maintainer, source and changelog, run-as context, risks, capabilities, host mounts, library hash and item mirror. Although the guide broadly cautions about generated files, accepted PRs contain item.yaml and check_metadata.py requires it.
- Use actual published SemVer image tag plus immutable digest; GHCR pull without credentials; no latest, no tag overwrite. Renovate handles future version updates.
- Keep catalog README to brief description/link, not a full guide. Use only supported markup. Document setup command and storage requirements in English upstream docs and PR description.
- Follow actual questions.yaml structure: standard groups, snake_case, defaults, labels, descriptions, show_if, private secret fields, ixVolume and Host Path ACL schema, UID/GID defaults 568, resource defaults 2 CPUs / 4096 MB.
- Keep Jinja blocks ordered like accepted apps; explicit environment calls, user envs, named container constants, literal single-use paths, health checks, ports, storage, permissions, portal, render. Do not add host networking, privilege, arbitrary mounts or extra containers just to mimic another app.
- Use the library permission helper rather than bespoke logic. Both modes skip nonempty directories per guide; host path auto-permissions are off unless explicitly opted in. Test-only creation and auto-permission options apply only to disposable fixtures. Check existing external path sentinel metadata and persistence separately.
- Check port uniqueness on current base. BookFetch image listens on fixed 8788 and its built-in health check uses that port; fixed target mapping keeps host port separately configurable. The allocator suggests 30000–40000 for new allocations, but 8788 passed previous uniqueness validation. Keep it unless current validation or reviewer requests an allocated host port. No second application port setting is exposed.
- Use meaningful real health checks, non-root, read-only root, no added capabilities or host management API/socket. The standard short-lived permissions helper is the only root container.
- Run the upstream metadata/port checks, dev validator, lint and all original ci.py scenarios in clean separate environments; also test functional security, disabled provider, persistence, bilingual setup and upgrades. Do not skip actual validation on failures.
- Verify all checks on the final candidate and inspect the actual diff; never mark upstream CI complete based on internal CI. Require real CDN icon and matching item metadata before final approval. Screenshots optional in the PR template, but English screenshots are helpful and should be manually reviewed before sharing.
- Disclose AI assistance in the existing PR template. Keep the existing PR, no duplicates or claiming acceptance before maintainer approval. Do not assume license accepted from silence; ask once, retain current license pending explicit decision.
- Record known limitations: original Docker CI is not a native TrueNAS catalog installation; actual ACL application and installer UI need platform verification; no guaranteed inclusion even with technical compliance.

## Lessons from accepted PRs

WatchZit #6796: maintainer requested eliminating duplicate port configuration sources, not just passing validation. BookFetch has a fixed internal listener/healthcheck and a configurable external port, not two user-editable settings for the same listener.

tspages #6781: maintainer requested README codebase style and usual CPU/memory defaults; accepted changes restored 2 CPUs / 4096 MB. Keep BookFetch defaults and short README.

Parson, Termalin, PassZit, BackupZit and WatchZit include item.yaml in merged additions. The repository generator and freshness check matter more than older or broad documentation wording about generated files.

Common additional network/storage groups exist in comparable apps but are not universal mandatory features. BookFetch deliberately exposes only its required data, book and export mounts and standard port controls; host networking is not needed. Additional arbitrary mount/network support would expand scope and must be justified and tested, not added blindly.

## Final status

The previous internal 1.0.9 candidate passed all official tool preflight jobs against the older pinned base, with temporary CDN fixture. The new internal candidate 1.0.10 shortens the README and reruns the official preflight at the current base with initial submission version 1.0.0. The official PR has not been modified in this audit. Actual CDN asset, official PR checks, native installation, license decision and human review remain pending.

## Final candidate 1.0.11 (2026-12-04)

Candidate 1.0.10 passed all four jobs in [47371451670](https://github.com/NyxorLabs/BookFetch/actions/runs/47371451670). Current master 20b85f1a7436afed50b482b1053f1f7bc79dd143 is six commits ahead of the last tested base; Muxarr takes 30651, the first free port reported by the prior allocator. Allocate 30652, the next reported free port, and require the current pinned base allocator to confirm it before applying the candidate. Keep the image's fixed 8788 listener and built-in healthcheck; existing Custom App deployments are unaffected. Copy the full Networks and Additional Storage schema from BookOrbit, with only the BookFetch service enum and snake_case storage_entry; no host-network switch. The standard library attaches networks and mounts optional storage. BookFetch 2.1.0 already discovers eligible explicitly mounted storage roots. Set BOOKFETCH_DATA_DIR from the same constant as the database mount, as required by the guide's template-owned ENV rule. Add optional writable ixVolume and read-only Host Path to actual mixed/host test cases, including runtime mounted-root discovery and write/read-only assertions. Render-only tests cover additional network aliases, SMB/NFS definitions, secure cookie flag, exposed and none bind modes. No real SMB/NFS server or native TrueNAS ACL test in CI; report these limitations. Actual PR must remain initial version 1.0.0, with nine files and real CDN asset pending. No new server image or license change. New test results pending.
