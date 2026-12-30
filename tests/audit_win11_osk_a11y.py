"""Chromium accessibility audit for the Windows-style on-screen keyboard (native input is never used)."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
URL = (ROOT / "index.html").as_uri()

def run():
    failures = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        context = browser.new_context(reduced_motion="reduce")
        page = context.new_page()
        page.set_default_timeout(2500)
        page.goto(URL)
        page.evaluate("document.getElementById('splashScreen').classList.add('hidden')")
        page.wait_for_function("!!window.OSK")
        for lang in ("ar", "en"):
            page.evaluate("l => setLanguage(l)", lang)
            page.locator("#oskFab").click()
            panel = page.locator("#oskPanel.show")
            panel.wait_for()
            if panel.get_attribute("role") not in ("dialog", "application"):
                failures.append(f"{lang}: OSK panel missing dialog role")
            if not panel.get_attribute("aria-label") and not panel.get_attribute("aria-labelledby"):
                failures.append(f"{lang}: OSK panel lacks accessible name")
            buttons = panel.locator("button")
            if buttons.count() < 2:
                failures.append(f"{lang}: too few OSK controls")
            for i in range(buttons.count()):
                b = buttons.nth(i)
                if not (b.get_attribute("aria-label") or b.get_attribute("title") or b.inner_text().strip()):
                    failures.append(f"{lang}: unnamed OSK control {i}")
            # Keyboard navigation must not throw and Escape must close the panel.
            page.keyboard.press("Tab")
            page.keyboard.press("Escape")
            if page.locator("#oskPanel.show").count():
                failures.append(f"{lang}: Escape did not close OSK")
        browser.close()
    if failures:
        raise AssertionError("; ".join(failures))

if __name__ == "__main__":
    run()
