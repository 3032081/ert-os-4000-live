"""Chromium check of the roll-along simulation, saved overlap and CSV."""
import base64
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

os.set_blocking(sys.stdout.fileno(), True)
app = (Path(__file__).resolve().parents[1] / "index.html").as_uri()
splash = "getComputedStyle(document.getElementById('splashActions')).display!='none'"

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width":1366,"height":768},accept_downloads=True)
    page.route("**/*",lambda r:r.continue_() if r.request.url.startswith(("file:","data:","blob:")) else r.abort())
    page.goto(app)
    page.wait_for_function(splash,timeout=60000)
    assert page.locator("#bootPct").text_content().strip()=="100%"
    page.evaluate("enterApp('new_gps');HELP.set({on:false});openModal('surveyMethods')")
    page.locator("[data-method=roll]").press("Enter")
    assert page.locator(".roll-view").is_visible()
    move = page.locator("button[onclick=\"rollAction('next')\"]")
    save = page.locator("button[onclick=\"rollAction('save')\"]")
    assert move.is_disabled()
    save.click()
    assert move.is_enabled()
    move.click()
    assert move.is_disabled()
    save.click()
    assert page.locator(".roll-view tbody tr").count()==2
    result = page.evaluate("""() => {
      const p=ROLL56.load(), segs=ROLL56.savedSegments(p), rows=ROLL56.merge(segs);
      const first=segs[0], next=segs[1];
      return {
        error:Math.max(...rows.map(r=>Math.abs(r.rho-100))),
        duplicates:first.rows.length+next.rows.length-rows.length,
        sameOverlap:JSON.stringify(first.electrodes.slice(8))===JSON.stringify(next.electrodes.slice(0,8)),
        span:[first.first, first.last, next.first,next.last],
        state:[p.saved,p.index]
      };
    }""")
    assert result["error"] < .001, result
    assert result["duplicates"] == 7 and result["sameOverlap"], result
    assert result["span"] == [1,16,9,24] and result["state"] == [2,1], result
    with page.expect_download() as download:
        page.locator("button[onclick=\"rollAction('export')\"]").click()
    csv = download.value.path().read_text(encoding="utf-8")
    assert "محاكاة" in csv.splitlines()[0]
    assert len(csv.splitlines()) == 65

    page.reload()
    page.wait_for_function(splash,timeout=60000)
    page.evaluate("enterApp('new_gps');HELP.set({on:false});openModal('surveyMethods')")
    page.locator("[data-method=roll]").press("Enter")
    assert page.locator(".roll-view tbody tr").count()==2
    assert page.evaluate("[ROLL56.load().saved,ROLL56.load().index]")==[2,1]

    data = base64.b64encode(page.locator(".roll-view").screenshot(type="jpeg",quality=62)).decode("ascii")
    for i in range(0,len(data),3000):
        print("MENU56 ar",i,data[i:i+3000],flush=True)

    page.set_viewport_size({"width":390,"height":844})
    page.evaluate("closeModal(true);setLanguage('en');openModal('surveyMethods')")
    page.locator("[data-method=roll]").press("Enter")
    assert page.locator(".roll-view").is_visible()
    assert page.locator(".roll-view tbody tr").count()==2
    assert "Combined pseudosection" in page.locator(".roll-view").text_content()
    browser.close()
