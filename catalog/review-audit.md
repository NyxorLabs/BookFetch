# TrueNAS catalog comparison: Audiobookshelf and BookOrbit

Reference revision: truenas/apps @ 2444eef7558750dfe51d7c16fbb43bb861b52fa7 (PR #6809 base). The files were fetched directly from that revision under ix-dev/community/audiobookshelf and ix-dev/community/bookorbit.

| File | Comparison and decisions |
| --- | --- |
| README.md | Both references use a heading and a linked one-sentence description. BookFetch retains its short description and user guide link for initial setup. |
| app.yaml | Common metadata keys and ordered YAML structure match BookOrbit, including risks before run_as_context. Audiobookshelf also uses min_scale_version; BookFetch retains its declared 25.10.0 minimum. Image/library versions, keywords, URLs, dates and container identities are app-specific. Empty icon and screenshots are pending actual CDN asset assignment; no fabricated URL in submitted files. |
| item.yaml | Both references use categories, icon_url, screenshots and tags. Same key structure; app-specific tags, empty pending icon. |
| ix_values.yaml | Same image/tag digest and container-utils image as both references; constants for container names and data path. Extra service images/database constants in references do not apply to BookFetch. |
| questions.yaml | Six groups in the same order as both apps. Compared shared blocks against BookOrbit: run_as and resources identical after app name substitution; network and labels differ only by app name, allocated port and absence of postgres (and blank line normalized); data, books/storage and book_drop/export storage schemas use the same structure with app-specific names/descriptions; additional_storage matches. Provider settings are BookFetch-specific. Boolean schema type is supported by other catalog apps. Host IPs, networks, labels, ACL remain legitimate installation UI options, not mandatory test values. |
| templates/docker-compose.yaml | BookOrbit is the closest template: same setup, explicit permissions helper, dynamic WebUI port, user envs, tmpfs, explicit mounts, additional storage loop, dependency activation, portal and render. Audiobookshelf uses the same conventions. BookFetch is single-service SQLite, so no database/internal service network. Python image uses the library HTTP healthcheck instead of wget/node and Uvicorn command override with original arguments and selected port (bazarr demonstrates the port-driven command pattern). Retain read-only root, tested 0770 storage/tmpfs permissions and tmpfs size; the library supports them, and other apps use read-only root and chmod (e.g. logforge-unicron, filestash, arti). Remove redundant exec:false because tmpfs defaults to noexec. |
| templates/test_values/basic-values.yaml | Both references use port 8080, resources/TZ/run_as, no host_ips/networks/labels/acl_enable. Match BookOrbit's section spacing and namespaced /opt/tests/mnt paths; three BookFetch storage volumes use the same ix_volume shape. Keep only app-specific configuration consumed by the template. |

## CI corrections after 7523297

- The PR base reports the next five free ports as 30651, 30652, 30653, 30654, 30655. Require membership, not that 30652 is first. The app's allocated default remains 30652 and is checked separately.
- The library Ports.render() merges IPv4 and IPv6 wildcard bindings into one mapping without host_ip; validate that actual representation, not two entries.
- Use the exact official fixture unchanged at 8080 for upstream checks; test loopback, actual default 30652, 8789 and 8790 with private regression inputs.
- Keep the seven-file PR package isolated from private fixtures and audit documentation. Preflight uses a temporary CDN icon only.

Native TrueNAS installation, official CI, CDN and license approval remain pending. A comparison does not imply maintainer approval.
