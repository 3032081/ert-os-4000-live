from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width, height, lang in [(1600, 1000, "en"), (1600, 1000, "ar")]:
        p = browser.new_page(viewport=dict(width=width, height=height), has_touch=width < 500)
        p.route('http**://**/*', lambda r: r.abort())
        p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
        def boot():
            p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
            p.evaluate("lang => {enterApp('new_gps'); setLanguage(lang)}", lang)
        boot()

        p.wait_for_function('_entered')
        p.locator('.brand').first.hover()
        p.mouse.down()
        p.wait_for_function('UI_EDIT.isOn()', timeout=18000)
        p.mouse.up()
        def state():
            return p.evaluate("JSON.parse(localStorage.getItem('ert_os_ui_layout_v1'))")
        def order():
            return p.locator('.hdr-acts > [data-ui-item]').evaluate_all('els=>els.map(e=>e.dataset.uiKey)')
        def swap():
            buttons = p.locator('.hdr-acts > button[data-ui-item]:visible')
            assert buttons.count()>=2
            old = order()
            buttons.nth(0).scroll_into_view_if_needed()
            buttons.nth(1).scroll_into_view_if_needed()
            buttons.nth(0).drag_to(buttons.nth(1), timeout=12000)
            assert old != order()
        def act(fn):
            p.locator('#uiEditBar button[onclick="UI_EDIT.'+fn+'"]').click()
        swap()
        act('resize(10)')
        act('set(false)')
        saved, prior = state(), order()
        assert saved['orders'] and 110 in saved['sizes'].values()
        p.evaluate('UI_EDIT.set(true)')
        swap()
        act('resize(-10)')
        assert state()['sizes'] != saved['sizes']
        act('hideSelected()')
        assert len(state()['hidden']) == len(saved['hidden'])+1
        act('revert()')
        assert state() == saved and order() == prior
        assert p.locator('.hdr-acts > .ui-hidden-el').count()==0
        act('set(false)')
        p.reload()
        boot()
        p.wait_for_function('_entered')
        p.evaluate('UI_EDIT.applyLayout()')
        assert state()==saved and order()==prior
        print(lang,'saved layout survived revert and reload')
        p.close()
    browser.close()
