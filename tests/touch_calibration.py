"""Check drawing touch calibration and localized help."""
import base64
import os
import sys
os.set_blocking(sys.stdout.fileno(),True)
from pathlib import Path
from playwright.sync_api import sync_playwright

app = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for lang in ('ar','en'):
        for w,h in [(390,844),(1366,768)]:
            page = browser.new_page(viewport={'width':w,'height':h},has_touch=True)
            page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
            page.goto(app)
            page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'",timeout=60000)
            assert page.locator('#bootPct').text_content().strip()=='100%'
            page.evaluate("l=>{enterApp('new_gps');HELP.set({on:false});setLanguage(l);openSettings('screen')}",lang)
            assert page.evaluate("""()=>Object.keys(LANG_CC).every(l=>
                ['#touchFitStart','#touchFitReset'].every(k=>{
                    const v=l==='ar'||l==='en'?ERT_HELP.keys[k]?.[l==='ar'?0:1]:
                        ERT_HELP[l]?.[k]||ERT_HELP.extra?.[l]?.[k];
                    return document.querySelector(k) && v?.trim();
                }))""")
            page.locator('#touchFitStart').tap()
            dialog=page.locator('#touchFitDialog')
            save=dialog.locator('button').last
            for i in range(6):
                assert save.is_disabled()
                r=dialog.locator('div').bounding_box()
                page.touchscreen.tap(round(r['x']+r['width']/2+9),round(r['y']+r['height']/2-5))
            assert save.is_enabled()
            save.tap()
            def point(kind):
                return page.evaluate("k=>touchFit.point({pointerType:k,clientX:109,clientY:95})",kind)
            x,y=point('touch')
            assert abs(x-100)<2 and abs(y-100)<2
            assert point('mouse')==[109,95]
            page.set_viewport_size({'width':h,'height':w})
            assert point('touch')==[109,95]
            page.set_viewport_size({'width':w,'height':h})
            assert point('touch')==[x,y]
            page.evaluate("openSettings('screen')")
            page.locator('#touchFitReset').tap()
            assert point('touch')==[109,95]
            page.close()
    browser.close()
