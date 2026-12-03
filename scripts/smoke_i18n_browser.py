"""CI-only Chromium smoke on a disposable container with synthetic credentials."""
import os
from pathlib import Path
import secrets
import subprocess
import time
import urllib.request
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright, expect

BASE = "http://127.0.0.1:18789"
OUT = Path("i18n-browser")
PASSWORD = "Browser1!" + secrets.token_hex(8)


def main():
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise SystemExit("Run only on disposable CI runner")
    OUT.mkdir(exist_ok=True)
    name = "bookfetch-i18n-" + secrets.token_hex(5)
    subprocess.run(["docker", "run", "-d", "--name", name,
                    "-e", "BOOKFETCH_SECURE_COOKIE=0",
                    "-e", "BOOKFETCH_YANDEX_ENABLED=0",
                    "-p", "127.0.0.1:18789:8788", "bookfetch-ci"], check=True,
                   stdout=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:
                with urllib.request.urlopen(BASE+"/api/v1/health", timeout=2) as r:
                    if r.status == 200:
                        break
            except OSError:
                time.sleep(1)
        else:
            raise TimeoutError("Application not ready")
        code = subprocess.check_output(["docker", "exec", name, "python", "-c",
            "from server.auth import issue_setup_code; from pathlib import Path; print(issue_setup_code(Path('/data/bookfetch.sqlite3')))"],
            text=True).strip()
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            errors = []

            def prepare(locale, viewport, mobile=False):
                context = browser.new_context(locale=locale, viewport=viewport,
                                              is_mobile=mobile, has_touch=mobile)
                # No external provider requests from the test browser.
                context.route("**/*", lambda route: route.continue_()
                              if urlparse(route.request.url).netloc == "127.0.0.1:18789"
                              else route.abort())
                page = context.new_page()
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                return context, page

            def check_page(page, lang):
                expect(page.locator("html")).to_have_attribute("lang", lang)
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "Horizontal page overflow"
                assert not errors, "Browser JS error: " + "; ".join(errors)

            def login(page, lang):
                page.goto(BASE+"/login?lang="+lang)
                expect(page.locator("#login")).to_be_visible()
                page.locator("#pw").fill(PASSWORD)
                page.locator("#login button[type=button]").click()
                expect(page.locator("#pw")).to_have_attribute("type", "text")
                page.locator("#login button[type=button]").click()
                page.locator("#login button").last.click()
                expect(page.locator("#accountname")).to_have_text("admin")
                check_page(page, lang)

            ctx, page = prepare("en-US", {"width": 1366, "height": 900})
            page.goto(BASE+"/login")
            expect(page.locator("#setup")).to_be_visible()
            check_page(page, "en")
            # Capture before entering the one-time setup code or password.
            page.screenshot(path=str(OUT/"setup-en-desktop.png"))
            page.locator("#code").fill(code)
            page.locator("#pw").fill(PASSWORD)
            page.locator("#repeat").fill(PASSWORD)
            page.locator("#submitsetup").click()
            expect(page.locator("#login")).to_be_visible()
            login(page, "en")
            ctx.close()

            for lang in ("en", "ru"):
                for mobile, width, height in ((False, 1366, 900), (True, 390, 844)):
                    ctx, page = prepare("en-US" if lang == "en" else "ru-RU",
                                         {"width": width, "height": height}, mobile)
                    login(page, lang)
                    suffix = lang+"-"+("mobile" if mobile else "desktop")
                    for tab in ("yandex", "search", "direct", "downloads", "settings"):
                        page.goto(BASE+"/#"+tab)
                        if tab == "downloads":
                            expect(page.locator("#jobpanel")).to_be_visible()
                        else:
                            expect(page.locator("#tab-"+tab)).to_be_visible()
                        check_page(page, lang)
                        page.screenshot(path=str(OUT/(tab+"-"+suffix+".png")))
                    for group in ("yandex", "profiles", "storage", "export", "limits", "opds", "integration", "system"):
                        page.locator('[data-settings-tab="'+group+'"]').click()
                        expect(page.locator('[data-settings-group="'+group+'"]')).to_be_visible()
                        check_page(page, lang)
                    page.locator("#system-health-check").click()
                    expect(page.locator("#system-health")).to_contain_text("Database ready" if lang == "en" else "База данных готова")
                    page.goto(BASE+"/users")
                    expect(page.locator("#usercreate")).to_be_visible()
                    expect(page.locator(".usercard").first).to_be_visible()
                    check_page(page, lang)
                    page.screenshot(path=str(OUT/("users-"+suffix+".png")))
                    other = "ru" if lang == "en" else "en"
                    page.locator('[data-ui-language="'+other+'"]').click()
                    expect(page.locator("html")).to_have_attribute("lang", other)
                    page.goto(BASE+"/#downloads")
                    check_page(page, other)
                    page.locator("#account-trigger").click()
                    page.locator("#logout").click()
                    expect(page.locator("#login")).to_be_visible()
                    check_page(page, other)
                    ctx.close()
            browser.close()
        print("PASS Chromium desktop/mobile RU/EN: setup, login, navigation, settings, users and language persistence")
    finally:
        subprocess.run(["docker", "rm", "-f", name], check=False, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    main()
