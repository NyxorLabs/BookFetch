# GHCR publication (RELEASE-001, alpha.37)

## Scope and approval

The owner decides whether to distribute BookFetch and handles legal matters independently. The existing review reports remain evidence, not clearance. Private-build CI permits reported unfixed Debian HIGH/CRITICAL findings only under the documented internal policy; in alpha.36.3 there were 393 such findings. Review the current candidate before authorizing distribution. Do not equate no blocking findings with absence of vulnerabilities.

The initial alpha.37 and alpha.39 workflow required explicit manual dispatch. The owner has now authorized automatic publication of new application versions after successful main-branch CI. The current workflow checks the literal application VERSION at the before and after commits of a main push. If it changed, the separate publish job runs after all existing required checks succeed. Same-version commits and pull requests do not publish. Manual dispatch with both original confirmations remains available for a missed or failed publication. A missing or invalid revision/version fails closed. Reports remain technical evidence, not clearance.

The workflow uses the built-in GITHUB_TOKEN. The test job retains read-only permissions; only the separate publishing job has packages: write. No personal token or new repository secret is required for publishing. The publishing job loads the exact tested archive after verifying its SHA-256, image ID, revision label and review evidence hashes. It publishes only the versioned image, without latest. An existing version tag is not deliberately overwritten; it must resolve to the same image ID. Registry lookup errors other than recognized missing-manifest errors block the job.

## First publication

1. Open https://github.com/NyxorLabs/BookFetch/actions/workflows/server-ci.yml and select Run workflow on main.
2. Select both confirmation options only after reviewing the authorization and residual security risk.
3. Review the test and publish jobs. A successful publish job records the tag and registry digest in the bookfetch-alpha37-publication artifact.
4. Open Packages in the account or linked repository and verify the actual package visibility. GHCR normally creates new packages private; a pre-existing package retains its visibility. The workflow does not modify visibility.
5. For public access the owner may separately choose Package settings -> Danger Zone -> Change visibility -> Public. GitHub does not allow making a public package private again. This affects the package, not the source repository. Consider the whole package's version history before changing visibility.

Target image:

```text
ghcr.io/nyxorlabs/bookfetch:2.0.0-alpha.37
```

This is a target until publication is confirmed by the workflow. No latest tag is created.

For a private pull use an authorized GitHub account and a classic PAT with read:packages. Store credentials securely on the target, not in Compose, source code, or chat. For a public package anonymous pull is available. The next deployment stage will test fresh TrueNAS Apps installation and registry authentication as needed. Do not change the existing installation's data or credentials.

References: https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry ; https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility ; https://docs.github.com/en/actions/tutorials/publish-packages/publish-docker-images

## Alpha.39 candidate

The current Server CI workflow targets `ghcr.io/nyxorlabs/bookfetch:2.0.0-alpha.39` and produces `bookfetch-alpha39-publication` upon successful manual dispatch with both owner confirmations. The alpha.37 tag and the tested catalog package are unchanged. Do not select the new tag on TrueNAS until publication is verified. Back up persistent data before any update.

## Automatic version publication (RELEASE-002)

The automatic policy starts with future version bumps; the already-running manual alpha.39 publication is independent. The concurrency group has changed so this configuration commit does not cancel that run. New runs in the same ref group do not cancel an active run. A new push may supersede a pending run; use the manual workflow for a missed version. Existing tags are checked and never deliberately overwritten. An existing tag with a different tested image ID fails the publish job. No latest tag or automatic TrueNAS upgrade is created. The catalog pin remains unchanged until explicitly updated. The current internal audit exception policy is unchanged. For a failed publish job rerun the failed job to reuse its tested artifacts when available.

Alpha.39.1 targets `ghcr.io/nyxorlabs/bookfetch:2.0.0-alpha.39.1` using RELEASE-002 automatic publication. Wait for successful publish before updating the installed app; the catalog pin is unchanged.

Alpha.39.2 targets `ghcr.io/nyxorlabs/bookfetch:2.0.0-alpha.39.2` via automatic publication after successful CI.

Alpha.39.3 targets `ghcr.io/nyxorlabs/bookfetch:2.0.0-alpha.39.3` via automatic publication after successful CI.

Alpha.40 targets `ghcr.io/nyxorlabs/bookfetch:2.0.0-alpha.40` via automatic publication after successful CI.

Alpha.40.1 targets `ghcr.io/nyxorlabs/bookfetch:2.0.0-alpha.40.1` via automatic publication after successful CI.

Beta.1 targets `ghcr.io/nyxorlabs/bookfetch:2.0.0-beta.1` after the existing CI gates and new offline upgrade regression. Catalog 1.0.2 continues to pin alpha.40.1 pending separate validation.

RC.1 targets `ghcr.io/nyxorlabs/bookfetch:2.0.0-rc.1` after the existing CI gates and offline upgrade regression from beta.1. Catalog 1.0.3 pins beta.1. No automatic stable promotion or catalog submission.

Release 2.0.0 targets `ghcr.io/nyxorlabs/bookfetch:2.0.0` following explicit operator continuation after RC.1 acceptance. The existing CI gates and artifact checks are unchanged; offline upgrade regression starts from RC.1. Catalog 1.0.3 continues to pin beta.1 pending the stable image digest. No latest tag, automatic NAS upgrade, source visibility change, or official catalog submission is implied.

Stable 2.0.0 publication succeeded in Server CI run 46807240264, publish job 143209577665, with digest sha256:3a8c08f4ab373e3ecd9772129b758f1b8db28dc6156c2ac468913abeb8ccecf3. Catalog candidate 1.0.4 pins that digest; this catalog-only commit leaves application VERSION unchanged and must not republish the stable tag.

## RELEASE-006 — stable latest alias

The owner authorized the additional `latest` tag for Docker Compose and other non-catalog deployments. The initialization workflow aliases the already published 2.0.0 image by its exact audited digest and source revision; it does not rebuild or overwrite the versioned tag. Future successful version publication promotes stable images only after validating their remote version, revision and tested image ID. Alpha, beta and RC versions never modify `latest`. Promotion refuses conflicting digests for the same stable version and does not downgrade a newer stable alias. Registry write jobs share a concurrency group; manual out-of-band registry changes are not covered by that group. The resulting alias manifest digest must equal the version tag digest. TrueNAS catalog and existing version-pinned examples stay pinned. No automatic application restart, NAS upgrade or GitHub Release is created by the alias workflow. The initialization workflow must succeed before the new tag can be advertised as available.

RELEASE-006 verified: initialization run 46926213511 succeeded, with `latest` resolving to 2.0.0 and digest sha256:3a8c08f4ab373e3ecd9772129b758f1b8db28dc6156c2ac468913abeb8ccecf3. Server CI 46926213472, history audit 46926213470 and installation examples 46926213315 also passed. Initialization is now a manual-only recovery workflow for the original 2.0.0 alias; future stable versions still promote through Server CI. No downgrade or version-tag overwrite is permitted.
