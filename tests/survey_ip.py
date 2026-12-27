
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
        page.locator('[data-method=ip]').press('Enter')
        page.evaluate("runSurveyIp()")
        assert page.evaluate("""() => { const u=ipRowsForSurvey(true), v=ipRowsForSurvey(false);
return u.every(r=>Math.abs(r.charge-25)<1e-5) && Math.max(...v.map(r=>r.charge)) > Math.min(...v.map(r=>r.charge)) && document.querySelectorAll('#surveyIpBody tbody tr').length===v.length; }""")
        if lang=='ar':
            shot=base64.b64encode(page.locator('.ip-survey').screenshot(type='jpeg',quality=58)).decode('ascii')
            for i in range(0,len(shot),3000): print('MENU59 ar',i,shot[i:i+3000],flush=True)
        page.evaluate("closeModal(true)")
    assert not errors, errors[:4]
    browser.close()
