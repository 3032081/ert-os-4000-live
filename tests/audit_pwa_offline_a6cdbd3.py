"""Offline/PWA smoke audit: verify local assets and an offline page boot."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
URL = (ROOT / "index.html").as_uri()

def run():
    failures = []
    manifest = ROOT / "manifest.webmanifest"
    worker = ROOT / "sw.js"
    if not manifest.exists():
        failures.append("manifest.webmanifest missing")
    if not worker.exists():
        failures.append("sw.js missing")
    if manifest.exists():
        text = manifest.read_text(encoding="utf-8")
        for token in ('"display": "standalone"', '"start_url"', '"icons"'):
            if token not in text:
                failures.append(f"manifest missing {token}")
    if worker.exists():
        text = worker.read_text(encoding="utf-8")
        if "cache" not in text.lower():
            failures.append("service worker has no cache handling")
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        context = browser.new_context(offline=True, service_workers="block")
        page = context.new_page()
        page.set_default_timeout(3000)
        page.goto(URL)
        if page.locator("html").count() != 1:
            failures.append("offline page did not boot")
        if page.title() == "":
            failures.append("offline page has no title")
        page.evaluate("document.getElementById('splashScreen').classList.add('hidden')")
        page.wait_for_timeout(200)
        if page.locator("#topHdr").count() != 1:
            failures.append("offline shell header missing")
        browser.close()
    if failures:
        raise AssertionError("; ".join(failures))

if __name__ == "__main__":
    run()
