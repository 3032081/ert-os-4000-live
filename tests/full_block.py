# «المخطط كامل»: the drawing fills the whole block; the readings keep their dashed limit, and targets and the report do not change
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(); cx = b.new_context(viewport=dict(width=1366, height=768)); p = cx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    url = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()
    def start():
        p.goto(url); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    start(); p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.wait_for_timeout(800)
    corner = """() => { draw2DSectionOn(document.getElementById('miniSecCanvas'), false); const c = document.getElementById('miniSecCanvas'), P = c._plot, k = c.width / SCR.rect(c).width; return [...c.getContext('2d').getImageData((P.pl + .03 * P.gw) * k, (P.pt + .9 * P.gh) * k, 1, 1).data].slice(0, 3); }"""
    p.evaluate("S.scanIdx = S.readings.length; setMiniMode('2d')"); empty = p.evaluate(corner)
    img = "() => [repSectionImg([]), capture3dVolumeImg()].join()"; rep = p.evaluate(img)
    p.locator('#ms-full').click(); full = p.evaluate(corner)
    ok('the corner is empty before and coloured after', sum(empty) < 90 < sum(full), (empty, full))
    ok('the button shows its state', p.evaluate("document.getElementById('ms-full').classList.contains('on')"))
    ok('outside the readings is still known as outside', p.evaluate("isCellMeasured(.03, .9) && !isCellRead(.03, .9) && isCellRead(.5, .3)"))
    ok('the report is the same', p.evaluate(img) == rep)
    ok('the map draws the same picture', p.evaluate("(() => { const c = sectionTexture(); return c.getContext('2d').getImageData(30, 300, 1, 1).data[3] > 200; })()"))
    p.evaluate("saveLastSession()"); start(); p.evaluate("enterApp('resume')"); p.wait_for_timeout(1200)
    ok('it stays after closing', p.evaluate('S.fullBlock') is True)
    p.evaluate("openModal('tomo'); setTomoMode('3d')"); p.wait_for_timeout(500)
    p.locator('#tm-full').click(); ok('the studio button turns it off', p.evaluate('S.fullBlock') is False)
    p.locator('#tm-full').click(); p.wait_for_timeout(500)
    for v in ({'volSliceX': .5}, {'volSliceZ': .4}, {'flipLR': True}): p.evaluate("v => { Object.assign(S, v); drawTomoCanvas(); }", v)
    R = p.evaluate("document.getElementById('tomoCanvas')._rulers")
    ok('length, width and depth are written at the sides', [q[0] for q in R] == ['الطول (م)', 'عرض الرسم (م)', 'العمق (م)'] and all(q[2] >= 2 for q in R), R)
    ok('and are those of the line', p.evaluate("(() => { const R = document.getElementById('tomoCanvas')._rulers; return R[0][1] === (S.count - 1) * spM() && R[1][1] === blockWidthM() && R[2][1] === effDepth(); })()"))
    state = "[map.getPitch() >= 20 ? '3d' : '2d', S.miniMode, S.tomoMode].join()"; seen = []
    p.locator('#tm-mode-tog').click(); p.wait_for_timeout(1100); seen.append(p.evaluate(state)); p.locator('#tm-mode-tog').click(); p.wait_for_timeout(1100); seen.append(p.evaluate(state)); p.evaluate("closeModal(true)")
    p.locator('#ms-mode-tog').click(); p.wait_for_timeout(1100); seen.append(p.evaluate(state)); p.locator('#gBtn3D').click(); p.wait_for_timeout(1100); seen.append(p.evaluate(state)); p.locator('#gBtn3D').click(); p.wait_for_timeout(1100); seen.append(p.evaluate(state))
    ok('2D / 3D of the studio, the section and the map change together', seen == ['2d,2d,2d', '3d,3d,3d', '2d,2d,2d', '3d,3d,3d', '2d,2d,2d'], seen)
    p.evaluate("openModal('tomo')"); p.evaluate("setLanguage('en')"); p.wait_for_timeout(300)
    ok('English', 'Full block' in p.locator('#tm-full').inner_text(), p.locator('#tm-full').inner_text())
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
