"""Localized survey descriptions."""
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
    page.evaluate("setLanguage('ur')")
    for width in (390,1366):
        page.set_viewport_size({'width':width,'height':844})
        page.evaluate("openModal('surveyMethods')")
        assert page.locator('[data-method]').count()==10
        assert page.evaluate("""()=>[...document.querySelectorAll('[data-method]')].every(b=>{
            const k=b.dataset.method, s=b.querySelector('small');
            return s.innerText.trim()===SURVEY_SUBS.ur[k] && getComputedStyle(s).direction==='rtl' && /[ء-ے]/.test(s.innerText) && !/[۰-۹٠-٩]/.test(s.innerText) && s.innerText!==SURVEY_SUBS.en[k] && b.scrollWidth<=b.clientWidth+2
        })""")
        page.evaluate("closeModal(true)")
    browser.close()
