"""Numerical and browser checks of simulated VES."""
import base64
import os
import sys
os.set_blocking(sys.stdout.fileno(),True)
from pathlib import Path
from playwright.sync_api import sync_playwright

app = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width':1366, 'height':768})
    page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
    page.goto(app)
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    assert page.locator('#bootPct').text_content().strip() == '100%'
    page.evaluate("enterApp('new_gps'); HELP.set({on:false})")
    for lang,width in [('ar',390),('ar',1366),('en',390),('en',1366)]:
        page.set_viewport_size({'width':width,'height':800})
        page.evaluate('l=>setLanguage(l)',lang)
        for key,run in [('ves','runVes(false)'),('profile','runProfile()'),('ip','runSurveyIp()'),('sp','runSurveySp()'),('earthing','runEarthing()'),('crosshole','void 0')]:
            page.evaluate('k=>openModal(k)',key)
            page.evaluate(run)
            panel=page.locator('[data-archive]')
            buttons=panel.locator('button')
            page.wait_for_selector('[data-archive] button:first-child:enabled')
            buttons.first.press('Enter', timeout=10000)
            page.evaluate('k=>{closeModal(true);openModal(k)}',key)
            buttons.nth(1).press('Enter')
            import json
            record=json.loads(panel.locator('pre').text_content())
            assert record['method']==key and record['simulation'] and record['values']
            table=panel.locator('table')
            assert table.locator('tbody tr').count()>0
            assert record['notice'] in table.locator('caption').text_content()
            with page.expect_download() as download:
                buttons.last.press('Enter')
            assert json.loads(download.value.path().read_text(encoding='utf8'))==record
            if key=='profile':
                page.evaluate("""()=>{const k=userKey('ert_survey_v1_profile'),d=JSON.parse(localStorage.getItem(k));d.values.rows=[[1,null]];localStorage.setItem(k,JSON.stringify(d));closeModal(true);openModal('profile')}""")
                buttons.nth(1).press('Enter')
                assert buttons.last.is_disabled() and panel.locator('table').count()==0
            page.evaluate('closeModal(true)')
    browser.close()
