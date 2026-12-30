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

        # rhoZoneLabel must safely handle invalid values instead of leaking NaN/Infinity.
        labels = page.evaluate("""() => [NaN, Infinity, -Infinity, null, 40].map(v => {
            try { return String(rhoZoneLabel(v)); } catch (e) { return 'THREW:' + e.name; }
        })""")
        assert all("THREW:" not in s and "NaN" not in s and "Infinity" not in s for s in labels), labels

        # A single reading must still render the resistivity curve without exceptions.
        page.evaluate("""() => {
            S.readings = [{a:1,b:2,m:3,n:4,rho:40,v:10,i:1,z:1,x:0,xN:0}];
            S.scanIdx = 1; S.scanning = false;
            if (typeof drawFieldSide === 'function') drawFieldSide();
        }""")
        assert page.locator("#fvRhoCurve").count() == 1
        assert page.evaluate("()=>document.querySelector('#fvRho').textContent.includes('40')")

        # ptLL interpolation must use adjacent GPS electrodes and retain six decimals.
        page.evaluate("""() => {
            S.electrodes = [{lat:30,lon:31},{lat:31,lon:32}];
            S.readings = [{a:1,b:2,m:3,n:4,rho:40,v:10,i:1,z:1,x:0,xN:.5}];
            S.scanIdx = 1;
            openModal('tbl');
        }""")
        page.wait_for_function("document.querySelector('#modalBg').classList.contains('show')")
        assert "30.500000" in page.locator("#modalBody").inner_text()
        assert "31.500000" in page.locator("#modalBody").inner_text()

        # Reopening Settings > Arrays must restore the trace log and its controls.
        page.evaluate("()=>{openSettings('arrays')}")
        page.wait_for_function("document.querySelector('#modalBody')")
        assert page.locator(".ag-tr-log").count() >= 1

        print(width, lang, labels)
        page.close()
    browser.close()
