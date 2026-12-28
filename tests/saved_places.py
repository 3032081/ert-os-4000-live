from pathlib import Path
from playwright.sync_api import sync_playwright

app = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()


def boot(page, lang):
    page.goto(app) if page.url == 'about:blank' else page.reload()
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    assert page.locator('#bootPct').text_content().strip() == '100%'
    page.evaluate("l=>{enterApp('new_gps'); HELP.set({on:false}); setLanguage(l)}", lang)


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for lang in ('ar', 'en'):
        for width, height in [(390,844), (1280,720)]:
            page = browser.new_page(viewport={'width':width, 'height':height}, has_touch=width==390)
            page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
            boot(page, lang)
            page.evaluate("""()=>{
                setSavedPins([{id:'sample',name:'QA-site',lat:1.25,lon:2.25,cat:'survey',lists:[]}]);
            }""")
            boot(page, lang)
            assert page.evaluate("getSavedPins().map(p=>[p.name,p.lat,p.lon])")==[['QA-site',1.25,2.25]]
            page.evaluate("openModal('saved_pins')")
            page.locator("[onclick*=flyToSavedPin]").filter(has_text='QA-site').first.wait_for(state='visible')
            page.evaluate("closeModal(true);setSavedPins([])")
            assert page.evaluate("getSavedPins().length")==0
            page.close()
    browser.close()
