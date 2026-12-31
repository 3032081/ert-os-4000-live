# «إخفاء الشرائط تلقائيًا»: the four bars leave a thin edge, open under the mouse, give their room to the drawing, and the choice stays after closing
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_context(viewport=dict(width=1366, height=768)).new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    url = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()
    def start(how):
        p.goto(url); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate(f"enterApp('{how}')"); p.wait_for_function('_entered'); p.wait_for_timeout(900)
    room = "document.getElementById('map').offsetHeight + document.getElementById('miniSecCanvas').offsetHeight"
    start('new_gps'); ok('off until turned on', not p.evaluate("document.body.classList.contains('autobars')")); before = p.evaluate(room)
    p.evaluate("openSettings('screen')"); p.locator('#scrBars').check(); p.evaluate('closeModal(true)'); p.mouse.move(683, 260); p.wait_for_timeout(900)
    after = p.evaluate(room); ok('the drawing takes their room', after - before > 150, (before, after))
    at = "([x, y]) => { const e = document.elementFromPoint(x, y); return ['topHdr','fieldActionBar'].find(i => e?.closest('#' + i)) || (e?.closest('footer') ? 'footer' : e?.closest('.mini-sec-h') ? 'sec' : ''); }"
    for sel, key in (('#topHdr', 'topHdr'), ('#fieldActionBar', 'fieldActionBar'), ('.mini-sec-h', 'sec'), ('.app > footer', 'footer')):
        r = p.locator(sel).bounding_box(); up = key in ('topHdr', 'sec'); x = r['x'] + r['width'] * .3; edge = r['y'] + 3 if up else r['y'] + r['height'] - 3; mid = r['y'] + r['height'] / 2
        hid = p.evaluate(at, [x, mid]); p.mouse.move(x, edge); p.wait_for_timeout(500); seen = p.evaluate(at, [x, mid]); p.mouse.move(683, 300); p.wait_for_timeout(900); gone = p.evaluate(at, [x, mid])
        ok(f'{key}: hidden, shown under the mouse, hidden again', hid != key and seen == key and gone != key, (hid, seen, gone))
    r = p.locator('#topHdr').bounding_box(); p.mouse.move(400, 3); p.wait_for_timeout(500); p.locator('#topHdr button', has_text='الإعدادات').first.click(); p.wait_for_timeout(500)
    ok('a button of a hidden bar works', p.evaluate("S._inSet === true || !!document.querySelector('.modal .hub')")); p.evaluate('closeModal(true)')
    start('resume'); ok('it stays after closing', p.evaluate("BARS.on() && document.body.classList.contains('autobars')"))
    p.evaluate("BARS.set(false)"); p.wait_for_timeout(500); ok('off gives the same screen as before', abs(p.evaluate(room) - before) < 3, (p.evaluate(room), before))
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
