
import base64
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
os.set_blocking(sys.stdout.fileno(),True)
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1366,'height':768})
    page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(('file:','data:','blob:')) else r.abort())
    page.goto((Path(__file__).resolve().parents[1]/'index.html').as_uri())
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'",timeout=60000)
    page.evaluate("enterApp('new_gps');HELP.set({on:false});openModal('surveyMethods')")
    page.locator('[data-method=profile]').press('Enter')
    page.locator('#profileDepth').fill('8')
    page.locator('#profileModel').select_option('1')
    page.evaluate('runProfile()')
    assert page.locator('#profileResult circle').count()==13
    data=page.evaluate("()=>[profileForward(4),profileForward(8),profileForward(4,true)]")
    assert all(abs(r['rho']-100)<.001 for r in data[0])
    assert all(abs(2*a['x']-b['x'])<.001 for a,b in zip(data[0],data[1]))
    assert data[2][6]['rho']<data[2][0]['rho']
    data=base64.b64encode(page.locator('.profile-view').screenshot(type='jpeg',quality=62)).decode('ascii')
    for i in range(0,len(data),3000): print('MENU55 ar',i,data[i:i+3000],flush=True)
    browser.close()
