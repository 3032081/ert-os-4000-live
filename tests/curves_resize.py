from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width, height, lang in [(1440, 960, 'en'), (390, 844, 'ar')]:
        p = browser.new_page(viewport=dict(width=width, height=height), has_touch=width < 500)
        p.route('http**://**/*', lambda r: r.abort())
        p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
        def boot():
            p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
            p.evaluate("lang => {enterApp('new_gps'); setLanguage(lang)}", lang)
        boot()

        def show():
            p.evaluate("S.mapDisabled=true; applyMapEnabledState()")
            p.locator('#fvRowSplit').wait_for(state='visible')
        def value():
            return p.evaluate("""() => [Number(localStorage.getItem('ert_fv_top_v1')),
                Number(document.querySelector('#mapOff').style.getPropertyValue('--fv-top-f'))]""")
        show()
        sizes = []
        for i, expected in enumerate([.55, .24, .40]):
            btn = p.locator('.fv-sz-btn').nth(i)
            if width < 500:
                btn.tap()
            else:
                btn.click()
            assert value() == [expected]*2, value()
            sizes.append(p.locator('.fv-r').bounding_box()['height'])
        assert sizes[0] < sizes[2] < sizes[1], sizes
        bar = p.locator('#fvRowSplit').bounding_box()
        box = p.locator('#mapOff').bounding_box()
        x = bar['x']+bar['width']/2
        y = bar['y']+bar['height']/2
        end = box['y']+42+.63*max(120,box['height']-42)
        if width < 500:
            cdp = p.context.new_cdp_session(p)
            for event, at in [('touchStart',y),('touchMove',end),('touchEnd',None)]:
                cdp.send('Input.dispatchTouchEvent',dict(type=event,touchPoints=[] if at is None else [dict(x=x,y=at)]))
        else:
            p.mouse.move(x,y)
            p.mouse.down()
            p.mouse.move(x,end,steps=6)
            p.mouse.up()
        saved = value()
        assert saved[0] == saved[1] and abs(saved[0]-.63)<.015, saved
        p.reload()
        boot()
        show()
        assert value() == saved, (value(),saved)
        print(width,lang,sizes,saved)
        p.close()
    browser.close()
