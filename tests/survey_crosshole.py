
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
        page.locator('[data-method=crosshole]').press('Enter')
        pass
        assert page.evaluate("""() => { const s=x=>({x,z:0}), p=(x,z)=>({x,z});
const surf=crossholeReference(100,s(0),s(5),s(1),s(4));
const analytic=100/(2*Math.PI)*(1-.25-.25+1);
const shallow=crossholeReference(100,p(0,2),p(8,2),p(0,4),p(8,4));
const deep=crossholeReference(100,p(0,8),p(8,8),p(0,10),p(8,10));
const model=FWD.apparent(()=>100,6,[[1,6,2,5]])[0];
return Math.abs(surf-analytic)<1e-9 && Math.abs(model-100)<1e-6 && shallow>deep && deep>0 && document.querySelector('.crosshole-study svg'); }""")
        if lang=='ar':
            shot=base64.b64encode(page.locator('.crosshole-study').screenshot(type='jpeg',quality=58)).decode('ascii')
            for i in range(0,len(shot),3000): print('MENU61 ar',i,shot[i:i+3000],flush=True)
        page.evaluate("closeModal(true)")
    assert not errors, errors[:4]
    browser.close()
