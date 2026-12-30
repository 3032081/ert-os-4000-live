"""Chromium checks for the 3-D cube auxiliary panels."""
import re
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

ROOT=(Path(__file__).resolve().parents[1]/"index.html").as_uri()

def run(page):
    page.set_default_timeout(8000)
    page.goto(ROOT)
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    page.evaluate("enterApp('new_gps')")
    page.wait_for_function("_entered")
    page.evaluate("setMiniHeightPct(55); setMiniMode('3d')")
    for selector in ("#msCutPanel", "#msColorPanel", "#miniSecCanvas"):
        expect(page.locator(selector)).to_be_visible()
    for panel in ("#msCutPanel", "#msColorPanel"):
        expect(page.locator(panel)).to_have_class(re.compile(r"\bcp-collapsed\b"))
        expect(page.locator(panel)).not_to_have_class(re.compile(r"\bcp-hidden\b"))
    # Open each panel through its real restore control, then verify actual collapse.
    page.locator("#msCutRestore").click()
    page.locator("#msColRestore").click()
    for panel in ("#msCutPanel", "#msColorPanel"):
        expect(page.locator(panel)).to_be_visible()
        expect(page.locator(panel)).not_to_have_class(re.compile(r"\bcp-collapsed\b"))
        expect(page.locator(panel)).not_to_have_class(re.compile(r"\bcp-hidden\b"))
    # Pointer-down outside an open panel must collapse it without hiding it.
    page.locator("#miniSecCanvas").click(position={"x": 2, "y": 2})
    for panel in ("#msCutPanel", "#msColorPanel"):
        expect(page.locator(panel)).to_have_class(re.compile(r"\bcp-collapsed\b"))
        expect(page.locator(panel)).not_to_have_class(re.compile(r"\bcp-hidden\b"))
    page.evaluate("window._cubeNeedH = Math.max(window.innerHeight + 1, 99999); setMiniHeightPct(1)")
    for panel in ("#msCutPanel", "#msColorPanel"):
        expect(page.locator(panel)).to_be_hidden()

if __name__ == "__main__":
    with sync_playwright() as pw:
        b=pw.chromium.launch()
        try: run(b.new_page(viewport={"width":1440,"height":900}, offline=True))
        finally: b.close()
