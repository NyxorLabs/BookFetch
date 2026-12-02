# TRUENAS-009 — live stable Custom App technical diagnostics

Operator supplied terminal output from the existing TrueNAS installation on 2026-12-02. This was an inspection of the running container, not a new deployment or an independent remote test.

| Check | Observed result |
| --- | --- |
| Container status | running, healthy |
| OCI version | 2.0.0 |
| OCI revision | d0626cbc8be4e6920c8b6f0fa335434b755d3f21 |
| Registry digest | sha256:3a8c08f4ab373e3ecd9772129b758f1b8db28dc6156c2ac468913abeb8ccecf3 |
| Runtime identity | 568:568 |
| Health endpoint | status ok, version 2.0.0, database ready |
| SQLite PRAGMA quick_check | ok, connection opened read-only |
| /data, /storage, /bookorbit-drop | bind mounts marked read-write; runtime os.access with W_OK and X_OK returned true for each |

The reported image revision and digest match the stable publication receipt. The diagnostic did not perform a write probe, change data, restart the container or test a restoration. Source host paths and credentials are omitted.

## Operator functional acceptance — 2026-12-02

The operator explicitly reported all eight stable-version functional checks passed: authorization/login, retained users and settings, electronic book download, audiobook download, pause/resume, BookOrbit export, Android interface, and data persistence after restart. These are operator-reported results, not independent test logs. Together with the terminal diagnostics, they complete the stable Custom App acceptance scope. No defects were reported in these checks.

## Remaining acceptance

- [x] Technical inspection of the existing stable Custom App.
- [x] Operator confirmation of stable-version login and retained users/settings.
- [x] Electronic and audio download, pause/resume and BookOrbit export.
- [x] Android interface and persistence after restart.
- [ ] Native catalog installation (distinct from Custom App and Docker CI).
- [ ] Maintainer response and actual catalog acceptance.

No image, version, runtime configuration or catalog definition changes. CI-001's documentation-only route was verified in run 46928017671 (scope success, full test and publish skipped), and history audit 46928017689 passed.
