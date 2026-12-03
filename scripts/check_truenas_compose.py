"""Check the self-contained TrueNAS template against the CLI image contract."""
import json
import subprocess
from pathlib import Path

import yaml

root = Path(__file__).resolve().parents[1]


def resolve(path):
    return json.loads(subprocess.check_output(
        ["docker", "compose", "-f", str(root / path), "config", "--format", "json"],
        cwd=root,
    ))["services"]["bookfetch"]


template = root / "deploy/truenas.yaml"
source = template.read_text(encoding="utf-8")
assert "${" not in source
# Compose versions may omit false-valued bind options in their JSON output.
# The source YAML must still explicitly disable host path creation on every mount.
declared_mounts = yaml.safe_load(source)["services"]["bookfetch"]["volumes"]
assert len(declared_mounts) == 3
assert {m["target"] for m in declared_mounts} == {"/data", "/storage", "/bookorbit-drop"}
for mount in declared_mounts:
    assert mount["type"] == "bind"
    assert mount["bind"]["create_host_path"] is False
app = resolve("deploy/truenas.yaml")
cli = resolve("compose.yaml")
assert app["image"] == cli["image"]
assert "build" not in app and "container_name" not in app
assert app["user"] == cli["user"] == "568:3000"
assert app["read_only"] is True
assert "ALL" in app["cap_drop"]
assert "no-new-privileges:true" in app["security_opt"]
assert set(app["environment"]) == set(cli["environment"])
assert all(not app["environment"][key] for key in ("BOOKFETCH_OAUTH_CLIENT_ID", "BOOKFETCH_OAUTH_CLIENT_SECRET", "BOOKFETCH_OAUTH_CALLBACK_URL"))
mounts = app["volumes"]
assert {m["target"] for m in mounts} == {"/data", "/storage", "/bookorbit-drop"}
assert len(mounts) == 3
assert len({m["source"] for m in mounts}) == 3
for mount in mounts:
    assert mount["type"] == "bind"
    assert mount["source"].startswith("/mnt/")
    assert mount.get("bind", {}).get("create_host_path", False) is False
assert {m["target"]: m["source"] for m in mounts} == {m["target"]: m["source"] for m in declared_mounts}
assert any(p["target"] == 8788 and str(p["published"]) == "8788" for p in app["ports"])
print("TrueNAS YAML matches the deployment contract.")
