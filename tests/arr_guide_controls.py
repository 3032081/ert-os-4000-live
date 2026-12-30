"""Chromium checks for injection-arrangement guide controls."""
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

ROOT=(Path(__file__).resolve().parents[1]/"index.html").as_uri()

def run(page):
    page.goto(ROOT)
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    page.evaluate("enterApp('new_gps'); openInject()")
    page.wait_for_function("_entered")
    page.evaluate("window._fvGuideStep=37; if (typeof _fvRenderGuide==='function') _fvRenderGuide(37)")
    guide=page.locator("#fvGuide")
    expect(guide).to_be_visible()
    assert guide.bounding_box()["y"] <= page.locator("#fvRhoCurve").bounding_box()["y"]
    for selector in ("#btnAgPrev","#btnAgPause","#btnAgNext"):
        expect(page.locator(selector)).to_be_visible()
        expect(page.locator(selector)).to_be_enabled()
    page.locator("#btnAgNext").click()
    page.locator("#btnAgPause").click()
    page.locator("#btnAgPrev").click()

if __name__=="__main__":
    with sync_playwright() as pw:
        b=pw.chromium.launch()
        try: run(b.new_page(viewport={"width":1440,"height":900},offline=True))
        finally: b.close()
