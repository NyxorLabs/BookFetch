# GHCR publication (RELEASE-001, alpha.37)

## Scope and approval

The owner decides whether to distribute BookFetch and handles legal matters independently. The existing review reports remain evidence, not clearance. Private-build CI permits reported unfixed Debian HIGH/CRITICAL findings only under the documented internal policy; in alpha.36.3 there were 393 such findings. Review the current candidate before authorizing distribution. Do not equate no blocking findings with absence of vulnerabilities.

The workflow publishes only on an explicit manual dispatch from main with both options selected: publish_candidate and owner_review. This records the owner's authorization and acceptance of remaining risks for that run. Ordinary pushes and pull requests still perform CI and export private artifacts but never publish.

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
