# Release preparation — internal candidates only

BookFetch is maintained as a private development candidate. This document distinguishes technical build acceptance from authorization to distribute source or binaries. It is not a license grant, a legal opinion, or a request to change repository visibility.

## Intended license scope

- First-party material whose rights have been established: intended PolyForm Noncommercial 1.0.0 terms, with the original license text and required notices.
- The attributed MIT search contribution retains its own MIT terms. Do not apply the proposed noncommercial restriction to independently licensed third-party components.
- Predecessor acknowledgements and hash comparisons are provenance evidence, not permission to redistribute protected code. Establish ownership and the applicable grants before making the code public.
- Software licensing does not grant rights to provider services, credentials or copyrighted books and other media. Review applicable access and content permissions separately.

## Release conditions

| Condition | Current decision | Evidence required to close |
| --- | --- | --- |
| Source rights and license scope | Open | File-level provenance, identified rightsholders, written permission where necessary, recorded scope of grants |
| Python and bundled native code | Open | Review exact versions, notices, wheel-contained native components and any source obligations |
| Debian, base image and FFmpeg | Open | Review exact installed binary/source versions and licenses; provide applicable notices and matching corresponding source, build scripts and patches as required by the relevant terms |
| Provider permissions | Open | Review permitted uses, authorization and applicable provider conditions |
| Security | Open | Review residual findings for the exact release image; private-build Debian exceptions are not public-release approval |
| Owner approval | Open | Explicit decision on the reviewed commit and image, registry access and repository visibility |

Do not treat a green workflow, absence of exact matching files, or availability of a source package name as sufficient evidence to close a condition. A rights or security review may require code changes, new permissions or a new candidate. Reassess whenever the source or image changes.

## Internal review packet

CI builds a single candidate image and records the image ID and exact Git revision. The private dependency-review artifact contains the runtime inventory, license evidence, license review, source provenance, Python audit and image vulnerability scan. The release-readiness reports identify and hash these inputs. The release-readiness script intentionally reports public release blocked; it is an evidence generator, not a workflow permission override.

The separate internal image artifact contains the compressed Docker image archive and a SHA-256 checksum file for the archive. Extract the GitHub artifact ZIP and verify the checksum in the directory containing both files using:

```bash
sha256sum -c bookfetch-alpha36-3-amd64.tar.gz.sha256
```

The checksum checks integrity against the accompanying CI file; it is not a signature, legal clearance, or permission to distribute. Match both artifacts to the same successful run and commit. Retain the evidence securely; the default Actions artifacts expire after 14 days.

## Deployment and publication are distinct

A private, authorized test on an owner's own server does not require making the repository public. Keep the existing installation and its data separate; follow the fresh-install paths and UID/GID in [DEPLOY-002](DEPLOY-002.md). Actual TrueNAS Apps installation, local image availability and pull-policy behavior must be validated on the target system before declaring deployment supported. Do not switch a running installation or expose a test image externally as part of this licensing stage.

Before any public release, complete the conditions above and prepare the final source/notice and corresponding-source arrangements as applicable. A separate reviewed change must enable publishing and select the intended visibility. The existing GHCR step is hard-disabled. No tags, releases or public packages are created by this document.

See [LICENSING](LICENSING.md), [NOTICE](../NOTICE.md), [AUTHORS](../AUTHORS.md), [THIRD_PARTY_LICENSES](../THIRD_PARTY_LICENSES.md), and [SEC-002](SEC-002.md).

## alpha.37 — owner-controlled publication

The owner has elected to handle legal review independently and proceed toward publication. The historical hard-disabled step is replaced by a separate opt-in publishing job; see [PUBLISH](PUBLISH.md). All automated evidence collection and internal security gates remain. Manual dispatch requires explicit authorization of distribution and acceptance of remaining risks for the candidate. Neither the workflow nor the report changes package/repository visibility or declares any legal gate cleared. The package's existing visibility determines who can pull it. A public package cannot be made private again. No automatic publishing on ordinary pushes or pull requests.

## RELEASE-002 — automatic version publication

The owner has authorized ongoing publication of new application versions after the existing CI gates. The workflow now runs the same artifact-verified GHCR publishing job on trusted main pushes that change the literal application VERSION, with manual dispatch retained for recovery. Same-version changes and pull requests cannot automatically publish. Existing tags are protected by the existing identity check; no latest tag, visibility change or NAS upgrade is implied. This is an operational publishing decision, not a change to the review report or a claim that outstanding legal and security conditions have been closed.
