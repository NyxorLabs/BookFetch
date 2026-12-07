"""Verify rendered catalog candidate against the published image and test values."""
import json
import sys
from pathlib import Path
import yaml

IMAGE = "ghcr.io/nyxorlabs/bookfetch:2.1.0@sha256:5af89d1e2342dd6b4f541b4ec2ffd65ef999c87d9f9d2477c43b4e6454229f82"
DEST = {"data": "/data", "storage": "/storage", "export": "/bookorbit-drop"}


def storage_entries(values):
    entries = [(key, target, values["storage"][key]) for key, target in DEST.items()]
    for store in values["storage"].get("additional_storage", []):
        target = store["mount_path"]
        key = (store.get("ix_volume_config", {}).get("dataset_name")
               if store["type"] == "ix_volume" else target.strip("/").replace("-", "_"))
        entries.append((key, target, store))
    return entries


def check(config, values):
    services = config["services"]
    app = services["bookfetch"]
    assert app["image"] == IMAGE, "unexpected image"
    assert str(app["user"]) == f'{values["run_as"]["user"]}:{values["run_as"]["group"]}'
    assert app["read_only"] is True and not app.get("privileged", False)
    assert "ALL" in app.get("cap_drop", []) and not app.get("cap_add")
    assert any("no-new-privileges" in x and "true" in x for x in app["security_opt"])
    assert app.get("network_mode") != "host"
    web_port = values["network"]["web_port"]
    port_number = int(web_port["port_number"])
    assert app["command"] == ["uvicorn", "server.app:app", "--host", "0.0.0.0", "--port", str(port_number), "--no-proxy-headers", "--no-access-log"]
    health = app["healthcheck"]["test"]
    assert health[0] == "CMD-SHELL" and len(health) == 2
    assert f"/dev/tcp/127.0.0.1/{port_number}" in health[1]
    assert "/api/v1/health" in health[1]
    mode = web_port["bind_mode"]
    ports = app.get("ports", [])
    if mode == "published":
        expected_hosts = set(web_port.get("host_ips") or ["0.0.0.0", "::"])
        # Ports.render() merges the two opposite-family wildcard bindings
        # into a single published port without an explicit host_ip.
        if {"0.0.0.0", "::"} <= expected_hosts:
            expected_hosts -= {"0.0.0.0", "::"}
            expected_hosts.add(None)
        assert len(ports) == len(expected_hosts)
        assert {p.get("host_ip") for p in ports} == expected_hosts
        assert all(int(p["published"]) == port_number and int(p["target"]) == port_number for p in ports)
    else:
        assert not ports
        if mode == "exposed":
            assert any(str(port).split("/")[0] == str(port_number) for port in app.get("expose", []))
    for network in values["network"].get("networks", []):
        name = network["name"]
        assert config["networks"][name]["external"] is True
        assert name in app["networks"]
        for container in network["containers"]:
            if container["name"] == "bookfetch":
                assert set(container.get("config", {}).get("aliases", [])) <= set(app["networks"][name].get("aliases", []))
    tmp = [x for x in app["tmpfs"] if x.startswith("/tmp:")]
    assert len(tmp) == 1
    opts = set(tmp[0].split(":", 1)[1].split(","))
    assert opts == {f'uid={values["run_as"]["user"]}', f'gid={values["run_as"]["group"]}'}
    volumes = {v["target"]: v for v in app["volumes"]}
    entries = storage_entries(values)
    assert set(volumes) == {target for _, target, _ in entries}
    managed = []
    external = []
    for key, target, store in entries:
        volume = volumes[target]
        assert bool(volume.get("read_only", False)) == bool(store.get("read_only", False))
        if store["type"] == "ix_volume":
            source = values["ix_volumes"][store["ix_volume_config"]["dataset_name"]]
            cfg = store["ix_volume_config"]
            if not cfg.get("acl_enable", False) and cfg.get("auto_permissions", True) and not store.get("read_only", False):
                managed.append(source)
            else:
                external.append(source)
        elif store["type"] == "host_path":
            cfg = store["host_path_config"]
            source = cfg["acl"]["path"] if cfg.get("acl_enable", False) else cfg["path"]
            external.append(source)
        else:
            assert store["type"] in ("cifs", "nfs")
            assert volume["type"] == "volume"
            driver = config["volumes"][volume["source"]]["driver_opts"]
            assert driver["type"] == store["type"]
            cfg = store[store["type"] + "_config"]
            assert driver["device"] == (f"//{cfg['server']}/{cfg['path'].strip('/')}" if store["type"] == "cifs" else f":{cfg['path']}")
            continue
        assert volume["source"] == source
    if managed:
        assert set(services) == {"bookfetch", "permissions"}
        perms = services["permissions"]
        actions = json.loads(config["configs"]["permissions_actions_data"]["content"])
        for action in actions:
            assert action["mode"] == "check" and not action["recursive"]
            assert (action["uid"], action["gid"]) == (values["run_as"]["user"], values["run_as"]["group"])
            assert action.get("chmod") == ("0770" if action["identifier"] == "data" else None), action["identifier"]
        assert {v["source"] for v in perms["volumes"] if v["type"] == "bind"} >= set(managed)
        assert not set(external).intersection(v.get("source") for v in perms["volumes"])
        assert app["depends_on"]["permissions"]["condition"] == "service_completed_successfully"
    else:
        assert set(services) == {"bookfetch"}
    assert app["environment"]["BOOKFETCH_EXPORT_ENABLED"] == ("1" if values["bookfetch"]["export_enabled"] else "0")
    assert app["environment"]["BOOKFETCH_DATA_DIR"] == "/data"
    assert app["environment"]["BOOKFETCH_SECURE_COOKIE"] == ("1" if values["bookfetch"]["secure_cookie"] else "0")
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
    if mode == "published":
        assert any(p["name"] == "Web UI" and int(p["port"]) == web_port["port_number"] for p in config["x-portals"])
    else:
        assert not config["x-portals"]
    print("Rendered catalog invariants passed.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: check_catalog_render.py COMPOSE VALUES")
    check(*(yaml.safe_load(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:]))
