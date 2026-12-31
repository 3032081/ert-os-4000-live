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
    names = page.evaluate("Object.values(COLOR_PALS).map(p => p.name)"); assert names[0] == 'ERT-4000' and {'RES2DINV', 'Surfer', 'Voxler', 'Zond2D'} <= set(names), names
    for name in names[1:] + names[:3]:
        page.evaluate('cycleColorPalette()')
        assert name in page.locator('#btnColorPal').text_content()
    # RES2DINV: its 17 colours, each one flat; Rainbow.clr of Surfer and Voxler at its six places
    page.evaluate("COLOR_UI.setPal('res2d')"); got = page.evaluate("Array.from({length:17}, (_, i) => [ertColorTRgb((i + .2) / 17), ertColorTRgb((i + .8) / 17)])")
    assert all(a == b for a, b in got) and got[0][0] == [0, 0, 128] and got[5][0] == [0, 255, 255] and got[8][0] == [0, 128, 0] and got[16][0] == [96, 0, 96], got
    for k in ('voxler', 'surfer'):
        page.evaluate(f"COLOR_UI.setPal('{k}')"); assert page.evaluate("[0, .2, .4, .6, .8, 1].map(t => ertColorTRgb(t))") == [[153,102,255],[0,0,255],[0,255,0],[255,255,0],[255,102,0],[255,0,0]]
    page.reload()
    page.wait_for_function("document.getElementById('btnColorPal').textContent.includes('Surfer')")
    browser.close()
