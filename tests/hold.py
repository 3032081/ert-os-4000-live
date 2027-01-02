"""A button whose word changes stays in its place, and so do those beside it. The size button is left out: it moves the whole bar, that is its work."""
import os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
def ok(name, good, info=''):
    print(('ok   ' if good else 'FAIL ') + name, '' if good else info)
    if not good: bad.append(name)
POS = "(()=>{const o={};document.querySelectorAll('.ms-row>.btn,.fab-btns>.btn').forEach((e,i)=>{const r=e.getBoundingClientRect();if(r.width&&getComputedStyle(e).visibility!=='hidden')o[e.id||i]=[r.left+r.width/2,r.top]});return o})()"
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for w, look, lang in ((1536, '3d', 'ar'), (1366, '3d', 'en'), (1366, '2d', 'ar')):
        p = b.new_page(viewport=dict(width=w, height=776)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto('file://' + ROOT + '/index.html')
        p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate("([l,g])=>{LOOK.set(l);enterApp('new_gps');setLanguage(g);HELP.set({on:false});S.scanIdx=5}", [look, lang]); p.wait_for_timeout(2400)
        for k, n in (('ms-mode-tog', 8), ('btnPauseBelow', 3), ('btnColorPal', 15)):
            a = p.evaluate(POS); worst = 0
            for _ in range(n): p.evaluate("k=>document.getElementById(k).click()", k); p.wait_for_timeout(130); c = p.evaluate(POS); worst = max([worst] + [max(abs(c[i][0] - a[i][0]), abs(c[i][1] - a[i][1])) for i in a if i in c])
            ok(f'{w} {look} {lang}: {k} moves nothing', worst <= 1.5, worst)
        x = [p.evaluate("()=>{toggleMapEnabled();return 0}"), p.wait_for_timeout(900), p.evaluate("document.getElementById('mapBtnToggleMap').getBoundingClientRect().left")][2]; p.evaluate("toggleMapEnabled()"); p.wait_for_timeout(900); y = p.evaluate("document.getElementById('mapBtnToggleMap').getBoundingClientRect().left"); ok(f'{w} {look} {lang}: the map button stays', abs(x - y) <= 1.5, [x, y])
        ok('no page errors', not err, err[:2]); p.close()
    b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
