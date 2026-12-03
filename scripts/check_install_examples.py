"""Validate and smoke-test the documented standalone examples using the published image."""
import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMAGE = "ghcr.io/nyxorlabs/bookfetch:2.0.11"
PIN = IMAGE + "@sha256:52bd19167ee7a1d45a2c6ec7918ff4c15fca24637b0234ea0f6d3ae6a753ee47"
EXAMPLES = {"standard": ("1", "0"), "opds": ("0", "0"), "bookorbit": ("1", "1")}


def run(args, **kwargs):
    return subprocess.run(args, check=True, text=True, **kwargs)


def output(args):
    return subprocess.check_output(args, text=True)


def check(name, flags):
    source = ROOT / "deploy/examples" / (name + ".yaml")
    with tempfile.TemporaryDirectory(prefix="bookfetch-example-") as tmp:
        root = Path(tmp)
        root.chmod(0o755)
        for folder in ("data", "storage", "export"):
            run(["sudo", "install", "-d", "-m", "770", "-o", "568", "-g", "3000", str(root / folder)])
        shutil.copyfile(source, root / "compose.yaml")
        dc = ["docker", "compose", "-p", "bookfetch-example-" + name, "-f", str(root / "compose.yaml")]
        try:
            cfg = json.loads(output(dc + ["config", "--format", "json"]))
            assert set(cfg["services"]) == {"bookfetch"}
            app = cfg["services"]["bookfetch"]
            assert app["image"] == IMAGE and "build" not in app
            assert app["user"] == "568:3000" and app["read_only"]
            assert app["cap_drop"] == ["ALL"] and "no-new-privileges:true" in app["security_opt"]
            assert app["environment"]["BOOKFETCH_YANDEX_ENABLED"] == flags[0]
            assert app["environment"]["BOOKFETCH_EXPORT_ENABLED"] == flags[1]
            assert app["environment"]["BOOKFETCH_SECURE_COOKIE"] == "0"
            assert all(not app["environment"].get(key) for key in ("BOOKFETCH_OAUTH_CLIENT_ID", "BOOKFETCH_OAUTH_CLIENT_SECRET", "BOOKFETCH_OAUTH_CALLBACK_URL"))
            assert {m["target"]: m["source"] for m in app["volumes"]} == {"/data": str(root / "data"), "/storage": str(root / "storage"), "/bookorbit-drop": str(root / "export")}
            assert len(app["ports"]) == 1
            port = app["ports"][0]
            assert port["host_ip"] == "127.0.0.1" and str(port["published"]) == "8788" and port["target"] == 8788
            run(dc + ["up", "-d", "--no-build", "--pull", "never", "--wait", "--wait-timeout", "180"])
            health = json.loads(output(["curl", "-fsS", "http://127.0.0.1:8788/api/v1/health"]))
            assert (health["status"], health["database"], health["version"]) == ("ok", "ready", "2.0.11")
            cid = output(dc + ["ps", "-q", "bookfetch"]).strip()
            assert output(["docker", "inspect", "--format", "{{.Image}}", cid]).strip() == output(["docker", "image", "inspect", "--format", "{{.Id}}", PIN]).strip()
            verify = """
import os, sqlite3, sys
from pathlib import Path
from server import storage, yandex, opds
p = Path('/data/bookfetch.sqlite3')
assert p.is_file()
assert (os.getuid(), os.getgid()) == (568, 3000)
assert all(os.access(d, os.W_OK | os.X_OK) for d in ('/data', '/storage', '/bookorbit-drop'))
assert yandex.enabled() == (sys.argv[1] == '1')
assert storage.load(p).export == ('/bookorbit-drop' if sys.argv[2] == '1' else '')
assert storage.load(p).export_audio == ''
assert opds.saved_catalogs(p) == {}
with sqlite3.connect(p) as db:
    assert db.execute('PRAGMA quick_check').fetchone()[0] == 'ok'
"""
            run(dc + ["exec", "-T", "bookfetch", "python", "-c", verify, *flags])
            run(dc + ["exec", "-T", "bookfetch", "python", "-c", "from pathlib import Path; Path('/storage/persistence-check').write_text('ok')"])
            run(dc + ["up", "-d", "--force-recreate", "--no-build", "--pull", "never", "--wait", "--wait-timeout", "180"])
            run(dc + ["exec", "-T", "bookfetch", "python", "-c", verify, *flags])
            run(dc + ["exec", "-T", "bookfetch", "python", "-c", "from pathlib import Path; assert Path('/storage/persistence-check').read_text() == 'ok'"])
            print(name + ": passed", flush=True)
        finally:
            subprocess.run(dc + ["logs", "--tail", "30"], check=False)
            try:
                run(dc + ["down", "--remove-orphans"])
            finally:
                run(["sudo", "rm", "-rf", "--", str(root / "data"), str(root / "storage"), str(root / "export")])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--static-only', action='store_true')
    args = parser.parse_args()
    standard = (ROOT / "deploy/examples/standard.yaml").read_text()
    for name in ("README.md", "README.en.md"):
        content = (ROOT / name).read_text()
        match = re.search(r"```yaml\n(services:\n[\s\S]*?)\n```", content)
        assert match and match.group(1).rstrip() == standard.rstrip(), name
    if args.static_only:
        print("README Compose snippets match the tracked standard example.")
        return
    run(["docker", "pull", PIN])
    run(["docker", "tag", PIN, IMAGE])
    for name, flags in EXAMPLES.items():
        check(name, flags)


if __name__ == "__main__":
    main()
