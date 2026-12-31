from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.route("http**://**/*", lambda route: route.abort())
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    page.evaluate("enterApp('new_gps')")
    for lang in "ar en fr es de tr ru zh ja ko pt it nl pl id uk vi el hi th fa ur".split():
        page.evaluate("l=>setLanguage(l)",lang)
        txt=page.evaluate("HELP.textOf({e:document.getElementById('btnColorPal')})[1]")
        assert all(x in txt for x in ['RES2D','Surfer','Zond2D','10–10000']), (lang,txt)
        assert lang=='en' or 'Resistivity from low' not in txt
    for name in ['RES2D','Surfer','Zond2D','Rainbow Pro','Thermal ERT','ERT-4000','RES2D','Surfer']:
        page.evaluate('cycleColorPalette()')
        assert name in page.locator('#btnColorPal').text_content()
    page.reload()
    page.wait_for_function("document.getElementById('btnColorPal').textContent.includes('Surfer')")
    browser.close()
