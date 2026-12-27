"""Chromium regression and screenshot of the simulated Wenner earthing view."""

import base64
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

os.set_blocking(sys.stdout.fileno(), True)
app = (Path(__file__).resolve().parents[1] / "index.html").as_uri()

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width":1366,"height":768})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("file:","data:","blob:")) else r.abort())
    page.goto(app)
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    assert page.locator("#bootPct").text_content().strip() == "100%"
    page.evaluate("enterApp('new_gps'); HELP.set({on:false})")
    for code in ("ar","en"):
        page.evaluate("l=>{setLanguage(l);openModal('surveyMethods')}", code)
        page.locator("[data-method=earthing]").press("Enter")
        page.locator("#earthingModel").select_option("layered")
        page.locator(".earthing-view button").press("Enter")
        page.wait_for_selector("#earthingResult tbody tr", timeout=60000)
        assert page.locator("#earthingResult tbody tr").count() == 6
        assert page.locator("#earthingResult svg circle").count() == 6
        if code == "ar":
            data = base64.b64encode(page.locator(".earthing-view").screenshot(type="jpeg", quality=62)).decode("ascii")
            for i in range(0,len(data),3000):
                print("MENU58 ar",i,data[i:i+3000],flush=True)
        page.evaluate("closeModal(true)")
    uniform, layered = page.evaluate("()=>[earthingForward(false),earthingForward(true)]")
    for [a,b,m,n], row in zip(uniform["quads"],uniform["rows"]):
        assert m-a == n-m == b-n
        assert abs(row["a"] - (m-a)*uniform["step"]) < 1e-8
        assert abs(row["rho"]-100) < .001, row
        assert abs(row["rho"] - 2*3.141592653589793*row["a"]*row["resistance"]) < 1e-8
    assert [q["a"] for q in uniform["rows"]] == [.5,1,1.5,2,2.5,3]
    rho = [row["rho"] for row in layered["rows"]]
    assert all(100 < v < 200 for v in rho), rho
    assert all(a < b for a,b in zip(rho,rho[1:])), rho
    assert not errors, errors[:3]
    browser.close()
