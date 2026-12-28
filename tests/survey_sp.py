
import base64
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
os.set_blocking(sys.stdout.fileno(),True)
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1366,'height':768})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(('file:','data:','blob:')) else r.abort())
    page.goto((Path(__file__).resolve().parents[1]/'index.html').as_uri())
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'",timeout=60000)
    assert page.locator('#bootPct').text_content().strip()=='100%'
    page.evaluate("enterApp('new_gps'); HELP.set({on:false})")
    for lang in ('ar','en'):
        page.evaluate("l=>{setLanguage(l);openModal('surveyMethods')}",lang)
        page.locator('[data-method=sp]').press('Enter')
        page.evaluate("runSurveySp()")
        assert page.evaluate("""() => { const s=spCurve(2,100,1,-10), c=spCurve(2,100,1,0);
return s[0].mv===0 && c[10].mv===0 && Math.abs(c[0].mv+c[20].mv)<1e-10 && Math.abs(spPotential(2,2,100)-200/(8**1.5))<1e-10 && document.querySelectorAll('#surveySpBody tbody tr').length===21; }""")
        if lang=='ar':
            shot=base64.b64encode(page.locator('.sp-survey').screenshot(type='jpeg',quality=58)).decode('ascii')
            for i in range(0,len(shot),3000): print('MENU60 ar',i,shot[i:i+3000],flush=True)
        page.evaluate("closeModal(true)")
    assert not errors, errors[:4]
    browser.close()
