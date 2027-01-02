"""The small arrow on a button with several choices opens their list; the press of the button itself stays what it was."""
import pathlib, sys
from playwright.sync_api import sync_playwright
URL = 'file://' + str(pathlib.Path(__file__).resolve().parent.parent / 'index.html'); bad = []
def ok(name, c, extra=''):
    print('ok  ' if c else 'FAIL', name, '' if c else extra)
    if not c: bad.append(name)
AT = "s=>{const b=document.querySelector(s),c=getComputedStyle(b,'::after'),r=b.getBoundingClientRect(),k=r.width/b.offsetWidth;return [r.left+(parseFloat(c.left)+8)*k,r.top+(parseFloat(c.top)+8)*k]}"
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for w, h, look in ((1366, 768, '3d'), (1280, 720, '2d'), (1920, 1080, '3d')):
        p = b.new_page(viewport=dict(width=w, height=h)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto(URL)
        p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); p.evaluate("l=>{LOOK.set(l);applySplashPreset('gold');enterApp('new_gps');HELP.set({on:false});S.scanIdx=S.readings.length}", look); p.wait_for_timeout(900); n = f'{w} {look}: '
        arrow = lambda s: (p.mouse.click(*p.evaluate(AT, s)), p.wait_for_timeout(120)); opened = lambda: p.evaluate('OPT.isOpen()')
        pick = lambda i: (p.locator('#optMenu .opt-i').nth(i).click(), p.wait_for_timeout(150))
        q = p.evaluate("(()=>{const r=document.getElementById('ms-mode-tog').getBoundingClientRect();return [r.right-9,r.bottom-7]})()"); p.mouse.click(*q); p.wait_for_timeout(150); ok(n + 'the press goes to the next choice, no list', p.evaluate('S.miniMode') == '3d' and not opened(), p.evaluate('S.miniMode'))
        arrow('#ms-mode-tog'); ok(n + 'the arrow opens the list and changes nothing', opened() and p.evaluate('S.miniMode') == '3d' and p.locator('#optMenu .opt-i').count() == 8)
        r = p.evaluate("(()=>{const r=optMenu.getBoundingClientRect();return [r.left,r.top,innerWidth-r.right,innerHeight-r.bottom]})()"); ok(n + 'the list is on the screen', min(r) >= 0, r); ok(n + 'the present one is marked', p.locator('#optMenu .on').count() == 1)
        pick(6); ok(n + 'a choice is taken at once', p.evaluate('S.miniMode') == 'xr' and not opened()); arrow('#ms-mode-tog'); arrow('#ms-mode-tog'); ok(n + 'the arrow closes it again', not opened())
        arrow('#ms-mode-tog'); p.keyboard.press('ArrowDown'); p.keyboard.press('Enter'); p.wait_for_timeout(150); ok(n + 'keys', p.evaluate('S.miniMode') == 'xr3', p.evaluate('S.miniMode')); arrow('#ms-mode-tog'); p.keyboard.press('Escape'); ok(n + 'Escape', not opened())
        arrow('#msSysBtn'); ok(n + 'the CT views have their own list in that place', opened()); p.keyboard.press('Escape'); p.evaluate("setMiniMode('2d')"); p.wait_for_timeout(150); arrow('#btnColorPal'); pick(3); ok(n + 'colours', p.evaluate('S.colorPal') == 'res2d'); arrow('#btnColorPal'); r = p.evaluate("(()=>{const r=optMenu.getBoundingClientRect();return [r.left,r.top,innerWidth-r.right,innerHeight-r.bottom]})()"); ok(n + 'the long list is on the screen', min(r) >= 0, r); p.mouse.click(w / 2, h / 3); ok(n + 'a press outside closes', not opened())
        arrow('#btnColorCfg'); pick(4); ok(n + 'number of colours', p.evaluate('S.colorCfg.count') == 24); arrow('#ms-size-tog'); pick(0); ok(n + 'size', p.evaluate('window._miniHtIdx') == 0 and 'توسيع الشكل' in p.evaluate("document.getElementById('ms-size-tog').textContent"))
        p.locator('#ms-size-tog').click(button='right'); ok(n + 'right click', opened()); p.keyboard.press('Escape'); arrow('#btnGridMode'); pick(1); ok(n + 'squares open their window', p.evaluate('S.openModalId') == 'grid'); p.evaluate('closeModal(true)')
        p.evaluate("openModal('tomo')"); p.wait_for_timeout(400); arrow('#tm-mode-tog'); ok(n + 'over a window too', opened() and p.evaluate("!!document.elementFromPoint(optMenu.getBoundingClientRect().x+20,optMenu.getBoundingClientRect().y+20).closest('#optMenu')")); pick(2); ok(n + 'studio', p.evaluate('S.tomoMode') == 'ct'); p.evaluate('closeModal(true)')
        p.evaluate("setLanguage('en')"); p.wait_for_timeout(300); arrow('#ms-mode-tog'); t = p.inner_text('#optMenu'); ok(n + 'one language', not any('\u0600' <= c <= '\u06ff' for c in t), t); ok(n + 'no page errors', not err, err[:2]); p.close()
print('failed:', bad or 'none'); sys.exit(1 if bad else 0)
