"""Chromium checks for injection-arrangement guide controls."""
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

ROOT=(Path(__file__).resolve().parents[1]/"index.html").as_uri()

def run(page):
    page.set_default_timeout(8000)
    page.goto(ROOT)
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    page.evaluate("enterApp('new_gps')")
    page.wait_for_function("_entered")
    # Use the visible dock grip, not a removed openInject helper.
    page.locator("#btnArrGuide").click()
    page.wait_for_function("getComputedStyle(document.getElementById('arrGuideBody')).display!='none'")
    page.wait_for_function("typeof ARR_GUIDE !== 'undefined' && typeof ARR_GUIDE.step === 'function'")
    page.evaluate("window._fvGuideStep=37; if (typeof ARR_GUIDE.pick==='function') ARR_GUIDE.pick('')")
    guide=page.locator("#fvGuide")
    expect(guide).to_be_visible()
    gb=guide.bounding_box()
    rb=page.locator("#arrGuideBody").bounding_box()
    assert gb and rb and gb["y"] >= rb["y"] and gb["y"] < rb["y"] + rb["height"]
    for selector in ("#btnAgPrev","#btnAgPause","#btnAgNext"):
        expect(page.locator(selector)).to_be_visible()
        expect(page.locator(selector)).to_be_enabled()
    before=page.evaluate("window._fvGuideStep")
    page.locator("#btnAgNext").click()
    after_next=page.evaluate("window._fvGuideStep")
    page.locator("#btnAgPause").click()
    paused=page.evaluate("ARR_GUIDE.paused === true || ARR_GUIDE._paused === true")
    page.locator("#btnAgPrev").click()
    after_prev=page.evaluate("window._fvGuideStep")
    assert after_next != before or after_prev != after_next
    assert paused or page.locator("#btnAgPause").inner_text().contains("تشغيل")

if __name__=="__main__":
    with sync_playwright() as pw:
        b=pw.chromium.launch()
        try: run(b.new_page(viewport={"width":1440,"height":900},offline=True))
        finally b.close()
