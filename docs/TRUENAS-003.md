# TRUENAS-003 — live NAS acceptance (alpha.38.2 milestone)

Status: instructions prepared; actual NAS installation and acceptance pending. Catalog package 1.0.1 passed CI runs 46709599242 and 46709598938. Runtime image remains 2.0.0-alpha.37; digest sha256:dd1e96f2c92178159e6568da8f32ccbccd2d191077070642565c131d4d5ffdf1.

## Supported local installation with native ixVolume

Use the TrueNAS SCALE 25.10 guided Custom App wizard, not Install via YAML. This is a separate local test installation, not an installed Community catalog package. The wizard supports native managed datasets and ACLs without editing hidden system datasets. Docker named volumes are not a substitute for testing native ixVolume.

Official reference: https://www.truenas.com/docs/scale/25.10/scaleuireference/apps/installcustomappscreens/

Before installing, verify that Apps has a storage pool, that the name bookfetch is unused, and that host port 8789 is available. Preserve existing applications and their data. If a collision exists, select a different unused name or port and adjust the instructions.

In Apps > Discover > Custom App, set:

- Application Name: bookfetch
- Image repository: ghcr.io/nyxorlabs/bookfetch
- Tag: 2.0.0-alpha.37
- Pull policy: Always pull
- Entrypoint and Command: leave empty (image defaults)
- Restart Policy: Unless Stopped
- Disable Builtin Healthcheck: unchecked
- Privileged: unchecked; no added capabilities or devices
- Custom User: enabled, UID 568, GID 568 (or the chosen shared group if needed)
- Host Network: unchecked
- Port: container 8788, host 8789, TCP
- Portal: Web UI, HTTP, Use Node IP, port 8789, path /
- Resources: 2 CPUs and 4096 MiB RAM; no GPU for initial acceptance

Environment:
- BOOKFETCH_YANDEX_ENABLED=1
- BOOKFETCH_EXPORT_ENABLED=0
- BOOKFETCH_SECURE_COOKIE=0

Do not add OAuth secrets to saved examples or diagnostics. Restrict HTTP to a trusted LAN.

Add three independent writable ixVolume storage entries (dataset name -> container mount path):
- data -> /data
- storage -> /storage
- export -> /bookorbit-drop

For each new ixVolume enable ACL and add USER ID 568 with Modify Access. Do not select any force option on an existing dataset. If the wizard requires an ACL entry for the group, add the chosen application group only after reviewing the desired access. Add a writable Tmpfs at /tmp, size 32 MiB. Do not manually create, mount, chmod, chown, or edit the hidden Apps datasets. The guided wizard does not expose every hardening field of the catalog template; this test is not equivalent to the full catalog deployment.

## First boot and evidence

Wait for the application to report Running. In the container shell, run:

    id
    python -c "import os,pathlib,sqlite3; print('uid/gid',os.getuid(),os.getgid()); print('mounts',[(p,os.path.ismount(p),os.access(p,os.W_OK|os.X_OK)) for p in ('/data','/storage','/bookorbit-drop')]); db=pathlib.Path('/data/bookfetch.sqlite3'); assert db.is_file(); c=sqlite3.connect('file:/data/bookfetch.sqlite3?mode=ro',uri=True); print('SQLite',c.execute('PRAGMA quick_check').fetchone()[0]); c.close()"

In a browser, visit http://NAS-IP:8789/api/v1/health. Expected response: status ok, version 2.0.0-alpha.37, database ready. The image includes its own healthcheck. The container shell check does not change library files.

Generate the one-time setup code in an interactive container shell:

    python -m server.admin setup-code

Open http://NAS-IP:8789 and create the administrator using the code. Keep the setup code and password private. If the shell does not have an interactive TTY, use the app's supported interactive shell rather than trying to bypass the setup process. No setup code or credentials should be sent to diagnostics.

## Acceptance checklist

1. New app starts and remains healthy; native ixVolume storage exists and old apps are unaffected.
2. Health endpoint and login work.
3. Restart the new app from TrueNAS UI, confirm the same administrator can log in and health remains ready.
4. Configure an authorized test source and verify a small permitted download; check persistence after stop/start.
5. For BookOrbit integration, switch only the empty export mount to an existing dedicated Host Path with correct write access; preserve data/storage. Never select force ACL or recursively change permissions on a shared dataset. Verify the app's configured export destination with a test authorized book. If data exists in the original export volume, preserve it before changing the mount. Do not assume changing a storage type migrates any data.
6. Before testing an image update, obtain a consistent backup of app data and verify restoration steps. Keep the existing installation separate; no update is claimed until a new image exists and is actually tested.

All live tests require operator confirmation. Do not use manual edits to app_configs/app_mounts or unsupported middleware bypasses. Native ixVolumes are convenient for testing; use independent backed-up Host Paths for important long-term data. No official catalog listing or source visibility change is part of this milestone.
