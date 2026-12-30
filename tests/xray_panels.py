from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width, height, lang in [(1440, 960, 'ar'), (1280, 800, 'en')]:
        p = browser.new_page(viewport=dict(width=width, height=height), offline=True)
        p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
        p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
        p.evaluate("lang => {enterApp('new_gps'); setLanguage(lang)}", lang)
        p.wait_for_function('_entered')
        p.set_default_timeout(8000)

        issues = []
        def check_panels(prefix, canvas):
            left, right = [p.locator('#'+prefix+s+'Panel') for s in ('Color','Cut')]
            for el in (left,right):
                el.wait_for(state='visible')
            boxes = [el.bounding_box() for el in (left,p.locator(canvas),right)]
            assert all(b and b['width']>0 and b['height']>0 for b in boxes)
            if lang=='ar':
                assert boxes[0]['x'] < boxes[1]['x'] < boxes[2]['x'], boxes
            for a,b in zip(sorted(boxes,key=lambda b:b['x']), sorted(boxes,key=lambda b:b['x'])[1:]):
                assert a['x']+a['width'] <= b['x']+.5, boxes

        def move(selector,n):
            slider=p.locator(selector)
            assert [slider.get_attribute(k) for k in ('min','max')]==['15','100']
            slider.fill(str(n))
            assert p.evaluate('Math.round(S.volAlpha*100)')==n
            if p.evaluate("Math.round(Number(localStorage.getItem('ert_vol_alpha_v1'))*100)")!=n:
                issues.append((selector,'storage',n))
            for css in ('[data-ar=alpha]','#tmAlpha'):
                if any(int(v)!=n for v in p.locator(css).evaluate_all('els=>els.map(e=>e.value)')):
                    issues.append((selector,css,n))
        p.evaluate("setMiniHeightPct(55);setMiniMode('3d')")
        check_panels('ms','#miniSecCanvas')
        for n in (15,100,46):
            page.evaluate("() => { setMiniHeightPct(50); drawMiniSection(); window._cubePanelAct('msColorPanel','show'); }")
            move('#msColorPanel [data-ar=alpha]',n)
        p.evaluate("S.tomoMode='3d';openModal('tomo')")
        check_panels('tm','#tomoCanvas')
        page.evaluate("() => window._cubePanelAct('tmColorPanel','show')")
        move('#tmColorPanel [data-ar=alpha]',73)
        move('#tmAlpha',38)
        p.evaluate("closeModal(true);openSettings('colors')")
        cfg='#modalBody input[type=range][oninput*="colVolAlphaVal"]'
        assert p.locator(cfg).input_value()=='38'
        move(cfg,67)
        p.reload()
        p.wait_for_function("typeof S!=='undefined' && S.volAlpha===0.67")
        print(lang,issues)
        assert not issues, issues
        p.close()
    browser.close()
