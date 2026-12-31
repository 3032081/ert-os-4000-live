from pathlib import Path
from playwright.sync_api import sync_playwright

APP = (Path(__file__).resolve().parents[1] / "index.html").as_uri()

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width, height, lang in [(1440, 960, "en"), (390, 844, "ar")]:
        page = browser.new_page(viewport={"width": width, "height": height}, has_touch=width < 500)
        page.route("http**://**/*", lambda route: route.abort())
        page.goto(APP)
        page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
        page.evaluate("(l)=>{enterApp('new_gps');setLanguage(l)}", lang)
        page.wait_for_function("_entered")

        labels = page.evaluate("""() => [NaN, Infinity, -Infinity, null, 40].map(v => {
            try { return String(rhoZoneLabel(v)); } catch (e) { return 'THREW:' + e.name; }
        })""")
        assert all("THREW:" not in s and "NaN" not in s and "Infinity" not in s for s in labels), labels

        page.evaluate("""() => {
            S.readings = [{a:1,b:2,m:3,n:4,rho:40,v:10,i:1,z:1,x:0,xN:0}];
            S.scanIdx = 1; S.scanning = false;
            if (typeof drawFieldSide === 'function') drawFieldSide();
        }""")
        assert page.locator("#fvRhoCurve").count() == 1
        assert page.evaluate("()=>document.querySelector('#fvRho').textContent.includes('40')")

        # ptLL interpolation must use adjacent GPS electrodes.
        interp = page.evaluate("""() => {
            S.electrodes = [{lat:30,lon:31},{lat:31,lon:32}];
            S.readings = [{a:1,b:2,m:3,n:4,rho:40,v:10,i:1,z:1,x:0,xN:.5}];
            S.scanIdx = 1;
            openModal('tbl'); const t = modalBody.innerText; closeModal(true); return t;
        }""")
        assert interp and "30.5" in interp and "31.5" in interp, interp

        # Reopening Settings > Arrays must select the arrays settings page.
        page.evaluate("()=>openSettings('arrays')")
        page.wait_for_function("document.querySelector('#modalBg')?.classList.contains('open')")
        assert page.evaluate("()=>S.settingsPage==='arrays'")
        assert page.locator("#modalBody").count() == 1

        print(width, lang, labels)
        page.close()
    browser.close()
