# Arranging the screen: the buttons inside a bar change places with each other, a group with its neighbour group, and all come back after closing or with Restore
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_context(viewport=dict(width=1366, height=768)).new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); url = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()
    def start(how):
        p.goto(url); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate(f"enterApp('{how}')"); p.wait_for_function('_entered'); p.wait_for_timeout(900)
    order = lambda box: p.evaluate("s => [...document.querySelector(s).children].filter(c => c.dataset.uiKey).map(c => c.dataset.uiKey)", box)
    def swap(box, a, c):
        before = order(box); B = [p.evaluate("k => { const r = document.querySelector(`[data-ui-key=\"${k}\"]`).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", k) for k in (a, c)]
        p.mouse.move(*B[0]); p.mouse.down(); p.mouse.move((B[0][0] + B[1][0]) / 2, B[1][1], steps=4); p.mouse.move(*B[1], steps=4); p.mouse.up(); p.wait_for_timeout(150)
        want = [c if k == a else a if k == c else k for k in before]; return order(box) == want, (before, order(box))
    start('new_gps'); first = order('.fab-btns'); p.evaluate('UI_EDIT.set(true)'); p.wait_for_timeout(300); vis = p.evaluate("[...document.querySelectorAll('.fab-btns>button')].filter(e => e.offsetParent).map(e => e.dataset.uiKey)")
    for i in range(len(vis) - 1): g, t = swap('.fab-btns', vis[0], vis[i + 1]); ok(f'operation bar: {vis[0]} and {vis[i + 1]} change places', g, t)
    ok('no survey was started by dragging', p.evaluate('!S.scanning && S.scanIdx === 0'))
    for box in ('.ms-row', '.hdr-acts', '#hdrExitStack', '.g-zoom-grp'):
        v = p.evaluate("s => [...document.querySelector(s).children].filter(e => e.offsetParent && e.dataset.uiKey).map(e => e.dataset.uiKey)", box); g, t = swap(box, v[0], v[1]); ok(f'{box}: two buttons change places', g, t)
    p.evaluate('UI_EDIT.revert()'); ok('Restore brings the first order back', order('.fab-btns') == first, order('.fab-btns'))
    g, t = swap('.fab-btns', vis[0], vis[-1]); kept = order('.fab-btns'); p.evaluate('UI_EDIT.set(false)'); start('resume'); ok('the order stays after closing', g and order('.fab-btns') == kept and kept != first, (kept, order('.fab-btns')))
    B = p.locator('.fab-btns > button:visible'); a, c = B.nth(0).bounding_box(), B.nth(2).bounding_box(); p.mouse.move(a['x'] + 20, a['y'] + 15); p.mouse.down(); p.mouse.move(c['x'] + 5, c['y'] + 15, steps=8); p.mouse.up(); ok('dragging without the edit mode still works', order('.fab-btns') != kept)
    p.evaluate("UI_EDIT.set(true)"); p.evaluate("HELP.set?.({ on:true })"); p.mouse.move(a['x'] + 30, a['y'] + 12); p.wait_for_timeout(1800); ok('no bubble while arranging', p.evaluate("!document.getElementById('helpBubble')?.classList.contains('show')"))
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
