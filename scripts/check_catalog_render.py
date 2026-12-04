"""Verify rendered catalog candidate against the published image and test values."""
import sys
from pathlib import Path
import yaml

IMAGE = "ghcr.io/nyxorlabs/bookfetch:2.1.0@sha256:5af89d1e2342dd6b4f541b4ec2ffd65ef999c87d9f9d2477c43b4e6454229f82"
DEST = {"data": "/data", "storage": "/storage", "export": "/bookorbit-drop"}


def check(config, values):
    services = config["services"]
    app = services["bookfetch"]
    assert app["image"] == IMAGE, "unexpected image"
    assert str(app["user"]) == f'{values["run_as"]["user"]}:{values["run_as"]["group"]}'
    assert app["read_only"] is True and not app.get("privileged", False)
    assert "ALL" in app.get("cap_drop", []) and not app.get("cap_add")
    assert any("no-new-privileges" in x and "true" in x for x in app["security_opt"])
    assert app.get("network_mode") != "host"
    ports = app["ports"]
    assert len(ports) == 1 and int(ports[0]["published"]) == values["network"]["web_port"]["port_number"]
    assert int(ports[0]["target"]) == 8788
    assert ports[0]["host_ip"] == "127.0.0.1"
    tmp = [x for x in app["tmpfs"] if x.startswith("/tmp:")]
    assert len(tmp) == 1
    opts = set(tmp[0].split(":", 1)[1].split(","))
    assert {"mode=0770", "size=33554432", f'uid={values["run_as"]["user"]}', f'gid={values["run_as"]["group"]}'} <= opts
    assert "exec" not in opts
    volumes = {v["target"]: v for v in app["volumes"]}
    assert set(volumes) == set(DEST.values())
    managed = []
    external = []
    for key, target in DEST.items():
        store = values["storage"][key]
        if store["type"] == "ix_volume":
            source = values["ix_volumes"][key]
            managed.append(source)
        else:
            source = store["host_path_config"]["path"]
            external.append(source)
        assert volumes[target]["source"] == source and not volumes[target].get("read_only", False)
    if managed:
        assert set(services) == {"bookfetch", "permissions"}
        perms = services["permissions"]
        assert {v["source"] for v in perms["volumes"] if v["type"] == "bind"} >= set(managed)
        assert not set(external).intersection(v.get("source") for v in perms["volumes"])
        assert app["depends_on"]["permissions"]["condition"] == "service_completed_successfully"
    else:
        assert set(services) == {"bookfetch"}
    assert app["environment"]["BOOKFETCH_EXPORT_ENABLED"] == ("1" if values["bookfetch"]["export_enabled"] else "0")
    assert app["environment"]["BOOKFETCH_SECURE_COOKIE"] == "0"
    assert app["environment"]["BOOKFETCH_YANDEX_ENABLED"] == ("1" if values["bookfetch"]["yandex_enabled"] else "0")
    for key, env in (("oauth_client_id", "BOOKFETCH_OAUTH_CLIENT_ID"),
                     ("oauth_client_secret", "BOOKFETCH_OAUTH_CLIENT_SECRET"),
                     ("oauth_callback_url", "BOOKFETCH_OAUTH_CALLBACK_URL")):
        expected = values["bookfetch"].get(key, "") if values["bookfetch"]["yandex_enabled"] else ""
        assert app["environment"][env] == expected, f"Unexpected OAuth configuration: {env}"
    for entry in values["bookfetch"]["additional_envs"]:
        assert app["environment"][entry["name"]] == entry["value"]
    if managed:
        assert not any(key.startswith("BOOKFETCH_OAUTH_") for key in services["permissions"].get("environment", {}))
    assert any(p["name"] == "Web UI" and int(p["port"]) == values["network"]["web_port"]["port_number"] for p in config["x-portals"])
    print("Rendered catalog invariants passed.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: check_catalog_render.py COMPOSE VALUES")
    check(*(yaml.safe_load(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:]))
