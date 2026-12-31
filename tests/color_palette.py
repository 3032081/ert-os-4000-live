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
    # a system brings its number of colours and its limits, and says where they come from
    for k in names and page.evaluate("Object.keys(COLOR_PALS)"):
        page.evaluate(f"COLOR_UI.setPal('{k}')"); c = page.evaluate("S.colorCfg"); own = page.evaluate("COLOR_PALS[S.colorPal].own"); rng = page.evaluate("COLOR_PALS[S.colorPal].range")
        lo, hi = page.evaluate("[Math.min(...S.readings.map(d => d.rho)), Math.max(...S.readings.map(d => d.rho))]")
        assert c['count'] == (own or [12])[0] and ([c['minRho'], c['maxRho']] == rng if rng else c['auto'] and abs(c['minRho'] - lo) <= 1 and abs(c['maxRho'] - hi) <= 1), (k, c, lo, hi)
        page.evaluate("COLOR_UI.setCfg({count:40, blend:33, gamma:1.4, minRho:5, maxRho:900}); COLOR_UI.reset()"); assert page.evaluate("[S.colorPal, S.colorCfg]") == [k, c], ('default is that of the chosen system', k)
    for lang in ('ar', 'en', 'fr', 'es'):
        page.evaluate("l => { setLanguage(l); COLOR_UI.setPal('res2d'); openSettings('colors'); }", lang); page.wait_for_timeout(300); txt = page.inner_text('#palInfo'); assert '17' in txt and (lang == 'ar' or not any('\u0600' <= q <= '\u06ff' for q in txt)), (lang, txt)
        if lang == 'ar': assert page.evaluate("[...document.querySelectorAll('.col-row')].every(r => { const [t, i, v] = [...r.children].map(e => e.getBoundingClientRect()); return Math.abs(t.left - i.right) < 24 && Math.abs(i.left - v.right) < 24; })"), 'slider beside its words'
    page.evaluate("closeModal(true); setLanguage('ar'); COLOR_UI.setPal('surfer')")
    page.reload()
    page.wait_for_function("document.getElementById('btnColorPal').textContent.includes('Surfer')")
    browser.close()
