"""Exercise an actual upstream-rendered Compose file on a disposable CI runner."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.request

import yaml
from check_catalog_render import check, storage_entries


def run(*args, capture=False, check_exit=True):
    return subprocess.run(args, check=check_exit, text=True,
                          stdout=subprocess.PIPE if capture else None,
                          stderr=subprocess.STDOUT if capture else None)


def metadata(path):
    # The runner user cannot traverse a dataset restricted to the app UID/GID.
    raw = run("sudo", "stat", "--format=%u %g %a %i", "--", str(path), capture=True).stdout.split()
    uid, gid, mode, inode = raw
    return int(uid), int(gid), int(mode, 8), int(inode)


def main():
    if len(sys.argv) != 3 or os.environ.get("GITHUB_ACTIONS") != "true":
        sys.exit("Usage on disposable GitHub runner: smoke_catalog.py COMPOSE VALUES")
    compose_path, values_path = (Path(p).resolve() for p in sys.argv[1:])
    config = yaml.safe_load(compose_path.read_text())
    values = yaml.safe_load(values_path.read_text())
    check(config, values)
    uid, gid = (values["run_as"][k] for k in ("user", "group"))
    project = "bookfetch-catalog-" + compose_path.stem
    compose = ("docker", "compose", "-p", project, "-f", str(compose_path))
    external = {}
    fixtures = {}
    expected_roots = {}
    entries = storage_entries(values)
    for key, target, store in entries:
        managed = store["type"] == "ix_volume"
        source = values["ix_volumes"][store["ix_volume_config"]["dataset_name"]] if managed else store["host_path_config"]["path"]
        path = Path(source)
        if (len(path.parts) != 5 or path.parts[:3] != ("/", "opt", "tests")
                or not path.parts[3].startswith("bookfetch") or path.name != key
                or path.exists() or path.is_symlink() or path.resolve() != path):
            raise ValueError(f"Unsafe or existing test fixture: {path}")
        # External data is an explicitly administrator-configured private fixture;
        # the template must not chmod an existing Host Path or ACL dataset.
        mode = "0755" if managed else ("0700" if key == "data" else "0770")
        run("sudo", "install", "-d", "-o", str(0 if managed else uid),
            "-g", str(0 if managed else gid), "-m", mode, str(path))
        fixtures[key] = path
        # Keep the application database private on managed data. Other
        # volume roots retain their existing mode, including external paths.
        expected_roots[key] = (uid, gid, 0o700 if key == "data" else (0o755 if managed else 0o770))
        if not managed:
            # A pre-existing nested file must not be changed by the permission helper.
            marker = path / "existing-sentinel"
            run("sudo", "install", "-o", "0", "-g", str(gid), "-m", "0640", "/dev/null", str(marker))
            external[path] = metadata(path)
            external[marker] = metadata(marker)

    def dc(*args, **kwargs):
        return run(*compose, *args, **kwargs)

    def wait_healthy(expected_version="2.1.0"):
        port = values["network"]["web_port"]["port_number"]
        url = f"http://127.0.0.1:{port}/api/v1/health"
        for _ in range(90):
            result = dc("ps", "-q", "bookfetch", capture=True)
            cid = result.stdout.strip()
            if cid:
                state = json.loads(run("docker", "inspect", "--format", "{{json .State}}", cid, capture=True).stdout)
                if state["Status"] == "exited" or state.get("Health", {}).get("Status") == "unhealthy":
                    raise RuntimeError(f"Container failed: {state['Status']}")
                if state.get("Health", {}).get("Status") == "healthy":
                    with urllib.request.urlopen(url, timeout=5) as response:
                        health = json.load(response)
                    assert health["status"] == "ok" and health["database"] == "ready"
                    assert health["version"] == expected_version
                    # Check the actual listener inside the container, not just host mapping.
                    probe = ("import socket, sys; "
                             "s=socket.create_connection((\"127.0.0.1\", int(sys.argv[1])), 3); s.close(); "
                             "s=socket.socket(); s.settimeout(3); "
                             "assert s.connect_ex((\"127.0.0.1\", 8788)) != 0; s.close()")
                    if port != 8788:
                        dc("exec", "-T", "bookfetch", "python", "-c", probe, str(port))
                    return
            time.sleep(2)
        raise TimeoutError("Container did not become healthy")

    def verify_locale():
        port = values["network"]["web_port"]["port_number"]
        for lang, heading in (("en", "Initial setup"), ("ru", "Первичная настройка")):
            url = f"http://127.0.0.1:{port}/login?lang={lang}"
            with urllib.request.urlopen(url, timeout=10) as response:
                html = response.read().decode("utf-8")
                assert f'<html lang="{lang}">' in html and heading in html
        print("PASS catalog setup in both languages")

    def verify_access(create):
        code = (
            "import os,sqlite3,pathlib,sys;"
            f"assert (os.getuid(),os.getgid())==({uid},{gid});"
            "db=pathlib.Path('/data/bookfetch.sqlite3');assert db.is_file();"
            "conn=sqlite3.connect('file:/data/bookfetch.sqlite3?mode=ro',uri=True);"
            "assert conn.execute('PRAGMA quick_check').fetchone()==('ok',);conn.close();"
            f"paths=[pathlib.Path(p)/'.catalog-ci-probe' for p in {tuple(target for _, target, store in entries if not store.get('read_only', False))!r}];"
            f"readonly=[pathlib.Path(p) for p in {tuple(target for _, target, store in entries if store.get('read_only', False))!r}];"
            "assert all((p/'existing-sentinel').is_file() and not os.access(p,os.W_OK) for p in readonly);"
            "from server.storage import mounted_roots;"
            f"assert set({[target for _, target, _ in entries if target.startswith('/extra-')]!r}) <= set(mounted_roots());"
            "[(p.write_text('persistent') if sys.argv[1]=='create' else None) for p in paths];"
            "assert all(p.read_text()=='persistent' for p in paths);"
            "tmp=pathlib.Path('/tmp/catalog-ci-probe');tmp.write_text('ok');tmp.unlink();"
            "assert not os.access('/app',os.W_OK);"
            "print(db.stat().st_ino)"
        )
        result = dc("exec", "-T", "bookfetch", "python", "-c", code,
                    "create" if create else "verify", capture=True)
        return int(result.stdout.strip())

    def verify_private_data_and_tmpfs():
        # Synthetic token only: verify the released image's own storage policy.
        # No provider request, real credential, or token output is involved.
        code = """
import os
import stat
import tempfile
from server import yandex
assert not yandex.TOKEN.exists()
try:
    yandex.save_token("catalog-ci-synthetic-token")
    assert yandex.read_token() == "catalog-ci-synthetic-token"
    for folder in (yandex.TOKEN.parent, yandex.TOKEN.parent.parent):
        assert stat.S_IMODE(folder.stat().st_mode) == 0o700
    assert stat.S_IMODE(yandex.TOKEN.stat().st_mode) == 0o600
finally:
    yandex.remove_token()
with tempfile.TemporaryFile(dir="/tmp") as f:
    chunk = b"x" * (1024 * 1024)
    for _ in range(40):
        f.write(chunk)
    f.flush()
    assert os.fstat(f.fileno()).st_size == 40 * 1024 * 1024
    f.seek(0)
    assert f.read(1) == b"x"
"""
        dc("exec", "-T", "bookfetch", "python", "-c", code)
        print("PASS synthetic token permissions and 40 MiB tmpfs write")
        data = fixtures["data"]
        # Host-side metadata is available even when the probe cannot traverse.
        for path in (data, data / "bookfetch.sqlite3"):
            owner, group, mode, _ = metadata(path)
            print(f"Private data metadata: {path.name} uid={owner} gid={group} mode={mode:04o}")
            assert owner == uid, "Unexpected private data owner"
        assert metadata(data)[:3] == (uid, gid, 0o700)
        # Do not infer supplementary credentials from docker exec --user.
        # The real container and two independently constructed identities must
        # all be denied; the latter distinguish an outsider from a member of apps.
        outsider = next(n for n in (65534, 65533, 65532) if n not in (uid, gid, 568))
        probe = """
import json
import os
import sys
role, expected_uid, expected_gid, required_groups = sys.argv[1:]
actual = sorted(set(os.getgroups()))
assert (os.getuid(), os.geteuid(), os.getgid(), os.getegid()) == (
    int(expected_uid), int(expected_uid), int(expected_gid), int(expected_gid))
caps = next(line.split()[1] for line in open("/proc/self/status") if line.startswith("CapEff:"))
assert int(caps, 16) == 0, "Probe has effective capabilities"
print(json.dumps({"role": role, "uid": os.geteuid(), "gid": os.getegid(),
                  "supplementary_groups": actual, "effective_capabilities": caps}), flush=True)
if required_groups != "inherited":
    assert set(actual) - {int(expected_gid)} == set(json.loads(required_groups)), "Unexpected supplementary groups"
traverse = os.access("/data", os.X_OK)
readable = os.access("/data/bookfetch.sqlite3", os.R_OK)
try:
    fd = os.open("/data/bookfetch.sqlite3", os.O_RDONLY)
except PermissionError:
    opened = False
else:
    os.close(fd)
    opened = True
print(json.dumps({"role": role, "traverse": traverse, "readable": readable,
                  "read_only_open": opened}), flush=True)
assert not traverse and not readable and not opened, "Private data boundary failed"
"""
        dc("exec", "-T", "--user", f"{outsider}:{outsider}", "bookfetch",
           "python", "-c", probe, "compose-exec", str(outsider), str(outsider), "inherited")
        image = config["services"]["bookfetch"]["image"]
        for role, groups in (("unrelated-user", []), ("apps-and-configured-group", sorted({568, gid}))):
            group_args = [arg for group in groups for arg in ("--group-add", str(group))]
            run("docker", "run", "--rm", "--network", "none", "--read-only",
                "--cap-drop", "ALL", "--security-opt", "no-new-privileges:true",
                "--user", f"{outsider}:{outsider}", *group_args,
                "--mount", f"type=bind,source={data},target=/data,readonly",
                "--entrypoint", "python", image, "-c", probe,
                role, str(outsider), str(outsider), json.dumps(groups))
        print("PASS owner-only private data: actual read-only open denied for all outsider probes")

    def verify_oauth():
        configured = values["bookfetch"]
        enabled = configured["yandex_enabled"]
        expected = [enabled and bool(configured.get("oauth_client_id")),
                    enabled and bool(configured.get("oauth_client_id") and configured.get("oauth_callback_url"))]
        code = ("import json;from server import yandex_oauth;"
                "print(json.dumps([yandex_oauth.implicit_available(),yandex_oauth.callback_available()]))")
        result = dc("exec", "-T", "bookfetch", "python", "-c", code, capture=True)
        assert json.loads(result.stdout) == expected, "OAuth readiness mismatch"

    try:
        # Seed the default managed-storage scenario with the previously published
        # image, then perform a real version change using the same mounts.
        if compose_path.stem == "basic-values":
            previous = compose_path.with_suffix(".previous.yaml")
            previous.write_text(yaml.safe_dump({"services": {"bookfetch": {
                "image": "ghcr.io/nyxorlabs/bookfetch:2.0.0@sha256:3a8c08f4ab373e3ecd9772129b758f1b8db28dc6156c2ac468913abeb8ccecf3"}}}), encoding="utf-8")
            dc("-f", str(previous), "up", "-d")
            wait_healthy("2.0.0")
            first = verify_access(True)
            dc("up", "-d", "--force-recreate", "--no-deps", "bookfetch")
            wait_healthy()
            assert verify_access(False) == first, "Database inode changed across upgrade"
            print("PASS catalog upgrade 2.0.0 -> 2.1.0; database and files persisted")
        else:
            dc("up", "-d")
            wait_healthy()
            first = verify_access(True)
        verify_oauth()
        verify_locale()
        verify_private_data_and_tmpfs()
        for key, path in fixtures.items():
            assert metadata(path)[:3] == expected_roots[key], f"Wrong root permissions: {key}"
        # Check that a subsequent permissions-helper invocation does not change
        # the mode or ownership of nonempty managed or external datasets.
        before_recheck = {path: metadata(path) for path in fixtures.values()}
        for key, target, store in entries:
            if not store.get("read_only", False):
                marker = fixtures[key] / ".catalog-ci-probe"
                before_recheck[marker] = metadata(marker)
        before_recheck[fixtures["data"] / "bookfetch.sqlite3"] = metadata(
            fixtures["data"] / "bookfetch.sqlite3")
        if "permissions" in config["services"]:
            dc("run", "--rm", "--no-deps", "permissions")
        for path, before in before_recheck.items():
            assert metadata(path) == before, f"Existing root metadata changed: {path}"
        for path, before in external.items():
            assert metadata(path) == before, f"External metadata changed: {path}"
        dc("up", "-d", "--force-recreate", "--no-deps", "bookfetch")
        wait_healthy()
        assert verify_access(False) == first, "Database inode changed across recreation"
        verify_oauth()
        verify_private_data_and_tmpfs()
        for path, before in external.items():
            assert metadata(path) == before, f"External metadata changed: {path}"
        print(f"PASS {project}: published image healthy; database and files persisted; external permissions preserved")
    finally:
        logs = dc("logs", "--no-color", capture=True, check_exit=False)
        compose_path.with_suffix(".log").write_text(logs.stdout or "", encoding="utf-8")
        dc("down", "--remove-orphans", check_exit=False)


if __name__ == "__main__":
    main()
