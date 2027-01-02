# A press on a line of the square shows it alone with its curves and section; a button shows all the saved lines as one block
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_context(viewport=dict(width=1366, height=768)).new_page(); errs = []; url = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()
    p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    def start(how): p.goto(url); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate(f"enterApp('{how}')"); p.wait_for_function('_entered'); p.wait_for_timeout(900)
    start('new_gps'); p.evaluate("HELP.set({ on:false }); S.spacingVal = 2; inpSpacing.value = 2; gridApply('on', true); gridApply('n', 5); gridApply('w', 20); closeModal(true); setMiniMode('3d')")
    ok('no button before two lines', not p.locator('#gridBar .sq-all').is_visible())
    p.evaluate("() => { for(let i = 0; i < 5; i++){ if(S.grid.cur !== i) gridGoto(i); S.electrodes.forEach(e => e.checked = true); S.readings.forEach(d => d.rho = +(d.rho * (1 + i / 10)).toFixed(1)); S.scanIdx = S.readings.length; if(i < 4) gridSaveLine(); } gridRedraw(); }"); p.wait_for_timeout(300)
    st = lambda: p.evaluate("[S.grid.cur, gridWhole(), S.readings === S.grid.lines[S.grid.cur], gridDone(), document.getElementById('fvRho').textContent]")
    def press(i): B = p.evaluate("i => { const c = document.getElementById('fvPlan'), r = SCR.rect(c), q = c._plan, k = c.getBoundingClientRect(), u = k.width / r.width; return [k.left + (q.x0 + q.w * .37) * u, k.top + (q.y0 + q.row * i) * u]; }", i); p.mouse.click(B[0], B[1] + 3); p.wait_for_timeout(250)
    pic = lambda i: p.evaluate("i => document.getElementById(i).toDataURL().length + document.getElementById(i).toDataURL().slice(-3000)", i)
    a = st(); ok('four saved, the fifth measured and not saved yet', a[:4] == [4, True, False, 4], a); press(0); one = st(); ok('line 1 opens alone and line 5 is not lost', one[:4] == [0, False, True, 5], one)
    c1, s1 = pic('fvRead'), pic('miniSecCanvas'); press(3); four = st(); ok('line 4: its own readings, curves and section', four[:3] == [3, False, True] and pic('fvRead') != c1 and pic('miniSecCanvas') != s1, four)
    if len(sys.argv) > 1: p.screenshot(path=sys.argv[1] + '1.png')
    p.locator('#gridBar .sq-all').click(); p.wait_for_timeout(300); ok('the button shows all lines as one block', st()[1] and p.evaluate("S.miniMode") == '3d' and p.evaluate("document.querySelector('#gridBar .sq-all').classList.contains('on')"), st())
    if len(sys.argv) > 1: p.screenshot(path=sys.argv[1] + '2.png')
    p.locator('#gridBar [data-line="2"]').click(); p.wait_for_timeout(200); ok('a line of the bar: that line alone', st()[:2] == [2, False], st()); p.evaluate('gridShowLine(3)')
    p.evaluate("S.grid.lines[2] = null; S.grid.vol = null; gridGoto(2)"); p.evaluate("S.scanIdx = 6; gridRedraw()"); press(1); ok('a line stopped half way is not thrown away', st()[0] == 2 and p.evaluate('S.scanIdx') == 6, st())
    p.evaluate("gridRedoLine(); S.miniMode = '2d'; drawMiniSection()"); p.locator('#gridBar .sq-all').click(); p.wait_for_timeout(200); ok('the block also of the lines saved so far', st()[1] and st()[3] == 4, st())
    p.evaluate("gridShowLine(1); setMiniMode('2d')"); t = p.evaluate("() => { const T = [], f = CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText = function(t, ...a){ if(this.canvas.id === 'miniSecCanvas') T.push(String(t)); return f.call(this, t, ...a); }; drawMiniSection(); CanvasRenderingContext2D.prototype.fillText = f; return T.join('|'); }"); ok('the 2D section names line 2', 'مقطع الخط 2' in t, t)
    # one mark on all the drawings
    p.evaluate("gridShowLine(3); setMiniMode('2d')"); el = lambda i, fx: p.evaluate("([i, fx]) => { const r = document.getElementById(i).getBoundingClientRect(); return [r.left + r.width * fx, r.top + r.height * .45]; }", [i, fx])
    mk = lambda: p.evaluate("[S.fvE, window._fvSelIdx, +(S.calX * (S.count - 1)).toFixed(2), +S.calZ.toFixed(3), S.calOn, S.grid.cur]"); xy = p.evaluate("() => { const c = document.getElementById('fvElec'), b = c.getBoundingClientRect(), k = b.width / SCR.rect(c).width; return [b.left + (24 + 8 / 15 * (SCR.rect(c).width - 48)) * k, b.top + b.height * .45]; }")
    s0 = pic('miniSecCanvas'); p.mouse.click(*xy); p.wait_for_timeout(250); m = mk(); q = p.evaluate("(q => [q.xN * 15, q.zN])(S.readings[_fvSelIdx])"); ok('electrode 9: marked on the electrodes, the curves and the section', m[0] == 8 and m[2] == 8 and m[4] and abs(q[0] - 8) <= .5 and pic('miniSecCanvas') != s0, (m, q))
    B = p.evaluate("() => { const c = document.getElementById('fvRead'), r = c.getBoundingClientRect(), k = r.width / SCR.rect(c).width, b = c._bars; return [r.left + (b.x0 + b.bw * 5.5) * k, r.top + r.height * .8]; }"); p.mouse.click(*B); p.wait_for_timeout(250); m2 = mk(); q = p.evaluate("(q => [+(q.xN * 15).toFixed(2), +q.zN.toFixed(3)])(S.readings[_fvSelIdx])"); ok('a bar of the curve: the same place on the section and its electrode', m2[1] != m[1] and m2[2:4] == q and m2[0] in (int(q[0]), int(q[0]) + 1), (m2, q))
    if len(sys.argv) > 1: p.screenshot(path=sys.argv[1] + '3.png')
    B = p.evaluate("() => { const c = document.getElementById('miniSecCanvas'), r = c.getBoundingClientRect(), k = r.width / SCR.rect(c).width, q = c._plot; return [r.left + (q.pl + q.gw * .4) * k, r.top + (q.pt + q.gh * .3) * k]; }"); p.mouse.click(*B); p.wait_for_timeout(250); m = mk(); ok('a press on the section marks the curve and the electrode', m[0] == 6 and abs(p.evaluate("S.readings[_fvSelIdx].xN * 15") - 6) < 1.1, m)
    press(1); m = mk(); ok('a press on the square: its line and the electrode there', m[5] == 1 and m[0] == round(.37 * 15), m)
    p.evaluate("() => { gridShowLine(3); setMiniMode('3d'); S.rotY = .5; S.rotX = .5; S.calOn = false; drawMiniSection(); LINK.clear(); }"); p.wait_for_timeout(200)
    at = lambda js: p.evaluate("() => { const c = document.getElementById('miniSecCanvas'), r = c.getBoundingClientRect(), k = r.width / SCR.rect(c).width, q = (" + js + ")(c); return [r.left + q[0] * k, r.top + q[1] * k]; }")
    B = at("c => { const f = c._faces.slice(0, 2).sort((p, q) => p.u[0][2] + p.u[2][2] - q.u[0][2] - q.u[2][2])[0]; return ['x', 'y'].map(a => f.p[0][a] * .42 + f.p[1][a] * .33 + f.p[2][a] * .11 + f.p[3][a] * .14); }"); turn = p.evaluate('S.rotY'); p.mouse.click(*B); p.wait_for_timeout(250); m = mk(); ok('a press on the block marks its electrode and reading', m[0] >= 0 and m[1] >= 0 and abs(m[2] - 6.6) < .8 and abs(m[3] - .25) < .08 and p.evaluate('S.rotY') == turn, m)
    p.mouse.move(B[0] - 160, B[1] + 20); p.mouse.down(); p.mouse.move(B[0] - 110, B[1] + 20, steps=4); p.mouse.up(); p.wait_for_timeout(100); ok('dragging still turns it and marks nothing', p.evaluate('S.rotY') != turn and mk()[:2] == m[:2], mk())
    p.evaluate("() => { S.rotY = .5; gridShowAll(); }"); p.wait_for_timeout(200); B = at("c => { const q = c._hit.filter(h => h[4][2] < .02 && Math.abs(h[4][1] * 4 - 1) < .3 && Math.abs(h[4][0] * 15 - 9) < .5).pop(), p = q[1]; return [(p[0][0] + p[2][0]) / 2, (p[0][1] + p[2][1]) / 2]; }"); p.mouse.click(*B); p.wait_for_timeout(300); m = mk(); ok('a press on the whole square: line 2, electrode 10, and it stays whole', m[5] == 1 and m[0] == 9 and m[1] >= 0 and st()[1], (m, st()))
    # X / Z lines, start and end on the whole square
    p.evaluate("() => { S.calOn = true; S.calX = .3; setCalStart(); S.calX = .7; setCalEnd(); S.calX = .5; drawMiniSection(); }"); p.wait_for_timeout(200); ok('start and end stand on the whole square', st()[1] and p.evaluate("miniSecCanvas._grab.length") == 2)
    B = at("c => c._grab[0].tab"); p.mouse.move(*B); p.mouse.down(); p.mouse.move(B[0] + 30, B[1], steps=4); p.mouse.up(); p.wait_for_timeout(150); v = p.evaluate("[S.calX1, S.calX2]"); ok('the start is pulled', abs(v[0] - .3) > .04 and v[1] == .7, v)
    B = at("c => [c._calPt.x, c._calPt.y]"); p.mouse.move(*B); p.mouse.down(); p.mouse.move(B[0] + 25, B[1] + 8, steps=4); p.mouse.up(); p.wait_for_timeout(150); v = p.evaluate("[S.calX, S.calX1]"); ok('the crossing of X and Z is pulled', v[0] != .5, v)
    if len(sys.argv) > 1: p.screenshot(path=sys.argv[1] + '4.png')
    p.locator('#ms-cal').click(); p.wait_for_timeout(100); ok('the button X / Z hides them', p.evaluate("!S.calOn && miniSecCanvas._grab.length === 0")); p.locator('#ms-cal').click(); ok('and shows them', p.evaluate("S.calOn && !!miniSecCanvas._calPt"))
    p.evaluate("clearCal?.()") if p.evaluate("typeof clearCal === 'function'") else None
    p.evaluate("LINK.electrode(5)"); u = p.evaluate("() => { const v = LINK.under(S.readings), q = S.readings[_fvSelIdx]; return [v.length, v[5], q.rho, v.every(Boolean)]; }"); ok('the point of an electrode has the resistivity of its bar', u[1] == u[2] and u[3], u)
    p.keyboard.press('Escape'); ok('Escape takes the mark away', mk()[:2] == [-1, -1], mk())
    # the map
    p.evaluate("S.mapDisabled = false; applyMapEnabledState(); gridShowLine(3)"); p.wait_for_timeout(1500)
    if p.evaluate("!MAP_OFF"):
        p.evaluate("map.jumpTo({ center:[S.electrodes[8].lon, S.electrodes[8].lat], zoom:20.5, pitch:0 }); setMiniMode('2d'); LINK.clear(); drawAllMapLayers(); drawGeoDepthOverlay()"); p.wait_for_timeout(400)
        p.evaluate("onElectrodeClick(4)"); m = mk(); ok('map: a press on an electrode marks it everywhere', m[0] == 4 and m[1] >= 0 and p.evaluate("electrodeMarkers[4].getElement().classList.contains('lk')"), m)
        p.evaluate("() => { const l = gridLL(gridLen() * 6 / 15, S.grid.gap), q = map.project([l.lon, l.lat]); LINK.onMap({ point:q }); }"); p.wait_for_timeout(300); m = mk(); ok('map: a press on a line of the square opens it', m[5] == 1 and m[0] == 6, m)
        p.evaluate("() => { drawGeoDepthOverlay(); const q = drawGeoDepthOverlay.place(.47, .3); LINK.onMap({ point:q }); }"); p.wait_for_timeout(300); m = mk(); ok('map: a press on the section marks the electrode and the reading', m[0] == 7 and abs(m[3] - .3) < .04 and m[1] >= 0, m)
        if len(sys.argv) > 1: p.screenshot(path=sys.argv[1] + '5.png')
    else: print('no map here: not tried')
    p.evaluate("saveLastSession()"); start('resume'); ok('after reopening the lines are there', p.evaluate('gridDone()') == 4)
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
