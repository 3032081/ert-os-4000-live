# The keyboard of the program: a key works when it is pressed, a number is calculated once and not for every digit, and a fraction can be written
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); errs = []
    p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.wait_for_timeout(900)
    p.evaluate("document.getElementById('drawer').classList.remove('closed')"); p.wait_for_timeout(500)
    p.evaluate("""() => { window.BUILT = 0; const was = rebuildSurvey; rebuildSurvey = function(...a){ BUILT++; return was.apply(this, a); }; OSK.setCfg({ sound:false, lang:'en' }); }""")
    key = lambda t: p.evaluate("t => { const k = [...document.querySelectorAll('#oskPanel .osk-k')].find(k => k.lastChild.textContent === t), r = k.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", t)
    def tap(t): p.mouse.move(*key(t)); p.mouse.down(); p.mouse.up()
    box = lambda i: p.evaluate("i => { const e = document.getElementById(i); return [e.type, e.value, document.activeElement === e]; }", i)
    p.evaluate("document.getElementById('hdrSearchInp').oninput = null; document.getElementById('hdrSearchInp').focus(); OSK.open()"); p.mouse.move(*key('b')); p.mouse.down(); ok('a letter comes when the key is pressed', box('hdrSearchInp')[1] == 'b', box('hdrSearchInp')); p.mouse.up(); ok('and only once', box('hdrSearchInp')[1] == 'b', box('hdrSearchInp')); p.evaluate("OSK.close(); document.getElementById('hdrSearchInp').value = ''")
    p.evaluate("document.getElementById('inpSpacing').focus(); OSK.setCfg({ mode:'numpad' }); OSK.open(); BUILT = 0"); n = len(box('inpSpacing')[1])
    for _ in range(n): tap('⌫')
    for t in ('1', '2', '.', '7', '5'): tap(t)
    ok('a fraction is written', box('inpSpacing')[1] == '12.75' and box('inpSpacing')[2], box('inpSpacing')); ok('nothing is calculated between the digits', p.evaluate('BUILT') == 0, p.evaluate('BUILT'))
    tap('↵'); ok('Enter: the box is a number again and the spacing is used', box('inpSpacing')[:2] == ['number', '12.75'] and p.evaluate('S.spacingVal') == 12.75, (box('inpSpacing'), p.evaluate('S.spacingVal')))
    p.evaluate("document.getElementById('inpTargetDepth').focus(); OSK.open()"); tap('⌫'); tap('⌫'); tap('2'); tap('5'); p.evaluate("document.getElementById('inpTargetDepth').blur()"); p.wait_for_timeout(100); ok('leaving the box uses the number', p.evaluate('S.targetDepthM') == 25 and box('inpTargetDepth')[0] == 'number', (p.evaluate('S.targetDepthM'), box('inpTargetDepth')))
    p.evaluate("document.getElementById('inpSpacing').focus()"); p.wait_for_timeout(50); tap('.'); tap('8'); p.keyboard.press('Escape'); ok('Escape closes it and gives a second point no place', not p.evaluate('OSK.isOpen()') and box('inpSpacing')[1] == '12.758'[:len(box('inpSpacing')[1])], box('inpSpacing'))
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
