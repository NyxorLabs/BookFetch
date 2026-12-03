"""Disposable CI-only upgrade smoke: actual previous and candidate containers.

The containers use network=none. All credentials, book bytes and accounts are
synthetic. No existing host dataset or user account is used.
"""
import hashlib
import http.cookiejar
import json
import os
from pathlib import Path
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

PREVIOUS_IMAGES = {
    "2.0.11": "ghcr.io/nyxorlabs/bookfetch:2.0.11@sha256:52bd19167ee7a1d45a2c6ec7918ff4c15fca24637b0234ea0f6d3ae6a753ee47",
    "2.1.0-rc.1": "ghcr.io/nyxorlabs/bookfetch:2.1.0-rc.1@sha256:2f5e3ff59fc503f3ca6bef1afa74fddefda8a92abc0e945afa70c23de031c122",
}
BASE = "http://127.0.0.1:8788"
DB = Path("/data/bookfetch.sqlite3")
STATE = Path("/data/.beta-ci-state.json")
TOKEN = "synthetic-beta-ci-token"
PROFILE = {"items": [{"id": "beta-ci", "name": "Beta test EPUB", "format": "epub",
                      "skip_completed": True}], "default_id": "beta-ci"}


def client(cookie=None):
    opener = urllib.request.build_opener(
        urllib.request.ProxyHandler({}),
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    if cookie:
        opener.addheaders = [("Cookie", "bookfetch_session=" + cookie)]
    return opener


def request(opener, path, body=None, status=200, raw=False, headers=None):
    h = dict(headers or {})
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(BASE + path, data=data, headers=h)
    try:
        response = opener.open(req, timeout=10)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        assert response.code == status, f"{path}: HTTP {response.code}, expected {status}"
        result = response.read()
        return result if raw else json.loads(result)


def digest_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def health(version):
    for _ in range(60):
        try:
            d = request(client(), "/api/v1/health")
        except (OSError, urllib.error.URLError):
            time.sleep(1)
            continue
        assert d["status"] == "ok" and d["database"] == "ready" and d["version"] == version
        return
    raise TimeoutError("BookFetch did not start")


def login(opener, username, password):
    request(opener, "/api/v1/auth/login", {"username": username, "password": password})


def seed(version):
    from server import auth, queue, storage
    health(version)
    assert os.getuid() == 568 and os.getgid() == 3000
    admin = client()
    password = "Beta1!" + secrets.token_hex(16)
    reader_password = "Reader1!" + secrets.token_hex(16)
    request(admin, "/api/v1/downloads", status=401)
    request(admin, "/api/v1/auth/setup",
            {"code": auth.issue_setup_code(DB), "password": password}, status=201)
    login(admin, "admin", password)
    jar = next(h.cookiejar for h in admin.handlers if isinstance(h, urllib.request.HTTPCookieProcessor))
    cookie = next(c.value for c in jar if c.name == "bookfetch_session")
    request(admin, "/api/v1/users", {"username": "beta-reader", "password": reader_password}, status=201)
    request(admin, "/api/v1/settings/profiles", PROFILE)
    limits = request(admin, "/api/v1/settings/audio-limits")
    limits["processing_workers"] = 2
    request(admin, "/api/v1/settings/audio-limits", limits)
    settings = request(admin, "/api/v1/settings/storage")["settings"]
    settings.update(work="/storage/work", books="/storage/books", export="/bookorbit-drop")
    saved = request(admin, "/api/v1/settings/storage", settings)["settings"]
    request(admin, "/api/v1/yandex/token", {"token": TOKEN})
    key = request(admin, "/api/v1/settings/integration/key", {})["key"]
    # Pending-provider fixtures are never claimed by the background worker.
    paused = request(admin, "/api/v1/downloads",
                     {"source_url": "https://example.invalid/paused.epub", "format": "epub",
                      "provider": "pending", "title": "Paused fixture"}, status=201)["id"]
    request(admin, f"/api/v1/downloads/{paused}/pause", {})
    job = request(admin, "/api/v1/downloads",
                  {"source_url": "https://example.invalid/complete.epub", "format": "epub",
                   "provider": "pending", "title": "Synthetic book"}, status=201)
    claimed = queue.claim(DB, ("pending",))
    assert claimed["id"] == job["id"]
    artifact = storage.result_file(DB, claimed)
    # A small self-authored EPUB fixture, never a provider download.
    with zipfile.ZipFile(artifact, "w") as z:
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="book.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
        z.writestr("book.opf", '<?xml version="1.0"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="id"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="id">beta-ci</dc:identifier><dc:title>Synthetic book</dc:title><dc:language>en</dc:language><meta property="dcterms:modified">2026-01-01T00:00:00Z</meta></metadata><manifest><item id="page" href="page.xhtml" media-type="application/xhtml+xml"/><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/></manifest><spine><itemref idref="page"/></spine></package>')
        z.writestr("page.xhtml", '<html xmlns="http://www.w3.org/1999/xhtml"><head><title>Fixture</title></head><body><p>Offline test fixture.</p></body></html>')
        z.writestr("nav.xhtml", '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"><head><title>Navigation</title></head><body><nav epub:type="toc"><ol><li><a href="page.xhtml">Fixture</a></li></ol></nav></body></html>')
    assert queue.finish(DB, job["id"], "completed", artifact.stat().st_size)
    exported = request(admin, "/api/v1/exports/" + job["id"], {})
    target = Path("/bookorbit-drop") / exported["filename"]
    sha = digest_file(artifact)
    assert digest_file(target) == sha
    state = {"password": password, "reader_password": reader_password, "cookie": cookie,
             "key": key, "paused": paused, "job": job["id"], "sha": sha,
             "export": exported["filename"], "storage": saved, "limits": limits}
    fd = os.open(STATE, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w") as out:
        json.dump(state, out)
    print("PASS previous image seeded: accounts, settings, token, queue, EPUB and export")


def verify(version, final=False):
    from server import yandex
    health(version)
    s = json.loads(STATE.read_text())
    with sqlite3.connect(f"file:{DB}?mode=ro", uri=True) as db:
        assert db.execute("PRAGMA quick_check").fetchone() == ("ok",)
    old = client(s["cookie"])
    assert request(old, "/api/v1/auth/me")["username"] == "admin"
    admin = client()
    login(admin, "admin", s["password"])
    reader = client()
    login(reader, "beta-reader", s["reader_password"])
    assert request(reader, "/api/v1/auth/me")["role"] == "user"
    request(reader, "/api/v1/users", status=403)
    assert request(admin, "/api/v1/profiles") == PROFILE
    assert request(admin, "/api/v1/settings/audio-limits") == s["limits"]
    assert request(admin, "/api/v1/settings/storage")["settings"] == s["storage"]
    assert request(admin, "/api/v1/yandex/status") == {"enabled": True, "configured": True}
    assert yandex.read_token() == TOKEN and yandex.TOKEN.stat().st_mode & 0o777 == 0o600
    request(client(), "/api/v1/integration/catalogs",
            headers={"Authorization": "Bearer " + s["key"]})
    request(client(), "/api/v1/users", status=401)
    assert request(admin, "/api/v1/downloads/" + s["paused"])["status"] == "paused"
    assert request(admin, "/api/v1/downloads/" + s["job"])["status"] == "completed"
    data = request(reader, "/api/v1/downloads/" + s["job"] + "/file", raw=True)
    assert hashlib.sha256(data).hexdigest() == s["sha"]
    assert digest_file(Path("/bookorbit-drop") / s["export"]) == s["sha"]
    assert request(admin, "/api/v1/exports/" + s["job"], {})["already_exported"] is True
    assert b'id="source-tabs"' in request(admin, "/", raw=True)
    for locale, heading in (("en", "Add books"), ("ru", "Добавить книги")):
        html = request(admin, "/?lang="+locale, raw=True).decode()
        assert '<html lang="'+locale+'">' in html and heading in html
        assert request(admin, "/api/v1/profiles") == PROFILE
        assert request(admin, "/api/v1/settings/storage")["settings"] == s["storage"]
        assert request(admin, "/api/v1/downloads/"+s["paused"])["status"] == "paused"
    assert '<html lang="ru">' in request(admin, "/", raw=True).decode()
    if final:
        assert request(admin, "/api/v1/downloads/" + s["paused"] + "/resume", {})["status"] == "queued"
        assert request(admin, "/api/v1/downloads/" + s["paused"] + "/pause", {})["status"] == "paused"
        request(admin, "/api/v1/auth/logout", {})
        request(admin, "/api/v1/auth/me", status=401)
    print(f"PASS {version}: persistence, permissions, sessions, file hash and idempotent export")


def run(*args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)


def main():
    if len(sys.argv) > 1:
        mode, version = sys.argv[1:]
        if mode == "seed":
            seed(version)
        elif mode in ("verify", "final"):
            verify(version, mode == "final")
        else:
            raise SystemExit("Unknown phase")
        return
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise SystemExit("Run only on disposable CI runner")
    # Only the runner has the CI helper. The same source is executed via
    # stdin inside the isolated previous/candidate application containers.
    if __package__:
        from .registry_retry import run_docker
    else:
        from registry_retry import run_docker
    previous_version = os.environ.get("BOOKFETCH_CI_UPGRADE_FROM", "2.0.11")
    previous = PREVIOUS_IMAGES[previous_version]
    print(f"Upgrade source: {previous}", flush=True)
    code = Path(__file__).read_bytes()
    name = "bookfetch-beta-upgrade-" + secrets.token_hex(6)
    with tempfile.TemporaryDirectory(prefix="bookfetch-beta-") as directory:
        root = Path(directory)
        root.chmod(0o755)
        for folder in ("data", "storage", "export"):
            run("sudo", "install", "-d", "-m", "0770", "-o", "568", "-g", "3000", str(root / folder))
        def remove():
            subprocess.run(["docker", "rm", "-f", name], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, check=False)
        def start(image, mode, version):
            run("docker", "run", "-d", "--name", name, "--network", "none",
                "--user", "568:3000", "--read-only", "--cap-drop", "ALL",
                "--security-opt", "no-new-privileges:true",
                "--tmpfs", "/tmp:rw,nosuid,nodev,noexec,size=32m,uid=568,gid=3000,mode=0770",
                "-e", "BOOKFETCH_YANDEX_ENABLED=1", "-e", "BOOKFETCH_EXPORT_ENABLED=1",
                "-e", "BOOKFETCH_SECURE_COOKIE=0",
                "-v", str(root / "data") + ":/data", "-v", str(root / "storage") + ":/storage",
                "-v", str(root / "export") + ":/bookorbit-drop", image)
            run("docker", "exec", "-i", name, "python", "-", mode, version, input=code)
        try:
            run_docker("pull", previous)
            version = subprocess.check_output(["docker", "image", "inspect", "bookfetch-ci",
                "--format", '{{index .Config.Labels "org.opencontainers.image.version"}}'], text=True).strip()
            start(previous, "seed", previous_version)
            remove()
            start("bookfetch-ci", "verify", version)
            remove()
            start("bookfetch-ci", "final", version)
            print("PASS offline version upgrade and second container recreation")
        finally:
            remove()
            # Only the ephemeral directory created by this invocation is removed.
            run("sudo", "rm", "-rf", "--", str(root))


if __name__ == "__main__":
    main()
