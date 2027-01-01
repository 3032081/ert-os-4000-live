"""Verify the saved-line repeat and percent pseudosection in Chromium."""
import base64
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

os.set_blocking(sys.stdout.fileno(), True)
ROOT = Path(__file__).resolve().parents[1]
BOOT = "getComputedStyle(document.getElementById('splashActions')).display !== 'none'"

SEED = """()=>{
    const line={name:'Synthetic test line',date:'2026-12-26 12:00:00', count:16,
      arr:'wenner',scen:'water',unit:'m',spacingVal:2,startLat:31,startLon:31,
      azDeg:90,shiftM:0,targetDepthM:12,tonMs:100,stacks:2,
      grid:{on:false},off:{0:['1-4-2-3']}};
    line.electrodes=Array.from({length:line.count},(_,i)=>({id:i+1,
      ...offsetLL(line.startLat,line.startLon,line.azDeg,i*line.spacingVal)}));
    localStorage.setItem(userKey('ert_os_saved_files_v1'),JSON.stringify([line]));
}"""

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for viewport, language in (({"width":1366,"height":768},"ar"),({"width":390,"height":844},"en")):
        ctx = browser.new_context(viewport=viewport, accept_downloads=True)
        page = ctx.new_page()
        page.route("**/*", lambda r:r.continue_() if r.request.url.startswith(("file:","data:","blob:")) else r.abort())
        page.goto((ROOT / "index.html").as_uri())
        page.wait_for_function(BOOT, timeout=60000)
        page.evaluate("enterApp('new_gps');HELP.set({on:false})")
        page.evaluate("l=>setLanguage(l)",language)
        page.evaluate(SEED)
        original=page.evaluate("()=>JSON.stringify([S.count,S.arr,S.scen,S.startLat,S.startLon,S.scanIdx,S.readings.length])")
        page.evaluate("openModal('surveyMethods')")
        page.locator("[data-method=timelapse]").press("Enter")
        page.locator("#tlRun").click()
        page.wait_for_function("()=>tlRestore()?.rows?.length > 0", timeout=30000)
        assert page.evaluate("()=>tlRestore().rows.every(r=>r.pct===0 && r.key!=='1-4-2-3')")
        mismatch=page.evaluate("""()=>{
            const line=tlLine(getSavedFiles()[0]), ref=tlModel(line,false);
            return tlDifference(ref,{...ref,line:{...line,arr:'dipole'}})===null
              && tlDifference(ref,{...ref,line:{...line,startLat:line.startLat+.01}})===null
              && tlDifference(ref,{...ref,line:{...line,electrodes:line.electrodes.toReversed()}})===null;
        }""")
        assert mismatch
        page.locator("#tlChange").select_option("1")
        page.locator("#tlRun").click()
        page.wait_for_function("()=>tlRestore()?.rows?.some(r=>Math.abs(r.pct)>.01)",timeout=30000)
        assert original==page.evaluate("()=>JSON.stringify([S.count,S.arr,S.scen,S.startLat,S.startLon,S.scanIdx,S.readings.length])")
        assert page.evaluate("()=>new Date(tlRestore().time)>new Date(tlRestore().date.replace(' ','T')+'Z')")
        with page.expect_download() as d:
            page.locator("button[onclick='tlCsv()']").click()
        assert Path(d.value.path()).read_text(encoding="utf-8").startswith("# SIMULATION")
        page.reload()
        page.wait_for_function(BOOT,timeout=60000)
        page.evaluate("enterApp('resume');openModal('timelapse')")
        page.wait_for_selector("#tlResult svg circle",state="attached",timeout=15000)
        assert page.locator("#tlResult svg circle").count()>0
        if language=="ar":
            raw=base64.b64encode(page.locator(".timelapse-view").screenshot(type="jpeg",quality=62)).decode("ascii")
            for i in range(0,len(raw),3000): print("MENU57 ar",i,raw[i:i+3000],flush=True)
        ctx.close()
    browser.close()
