# TrueNAS catalog review: third review corrective audit

Upstream reference: truenas/apps @ 2444eef7558750dfe51d7c16fbb43bb861b52fa7. Review: truenas/apps#6809, 7 December 2026.

## Seven-file scope

- README.md: heading and project description follow Audiobookshelf; BookFetch user-guide link is project-specific.
- app.yaml and item.yaml: generated metadata structure, library version/hash and catalog version checked by upstream metadata tools. CDN icon remains deliberately empty; only a temporary local validation fixture is used. License eligibility remains a maintainer decision.
- ix_values.yaml: image digest, container-utils image and container names follow Audiobookshelf conventions; data path is application-specific.
- questions.yaml: shared group ordering and common fields compared line-by-line with Audiobookshelf and Linkding. Retain the application's own provider, export, storage and cookie options. Default port 30652 remains subject to upstream port validation. No removal of real installation UI options merely because the minimal fixture omits them.
- templates/docker-compose.yaml: keep previously reviewed explicit storage and dependency pattern (Audiobookshelf), user-selected port and library healthcheck. Read-only root and writable tmpfs are intentional; see logforge-unicron and ktn-enclosure-manager for analogous methods. Explicit chmod is a supported library option (filestash and arti use it with app-specific modes); BookFetch keeps its tested 0770 storage policy. The command override preserves the published image's arguments except port (bazarr demonstrates port-driven command override).
- templates/test_values/basic-values.yaml: follow Audiobookshelf/Calibre Web/Linkding shared fixture structure, order, and /opt/tests/mnt paths. Remove host_ips, networks, labels, and acl_enable; do not restate library defaults. The BookFetch-specific required config stays. Default port 30652 is intentionally tested instead of the examples' 8080.

## Regression separation

The loopback-only fixture and explicit ACL/default values are retained outside the submitted package in catalog/test-fixtures. The exact official fixture is rendered separately before private fixtures are copied, and an isolated upstream-preflight job validates and runs the seven-file package. The library defaults missing host_ips to IPv4 and IPv6 wildcard binds, missing networks and labels to empty lists, missing ACL to false. The private fixture stays loopback-only for local runtime tests. The CI checks the rendered port mapping and command for both fixtures.

This audit is not upstream approval. Native TrueNAS installation and official GitHub checks remain pending.
