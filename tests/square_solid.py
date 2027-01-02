# The whole square is a solid block: no hole where nothing was measured, filled on request («المخطط كامل»), and the electrodes of the realistic ground are seen with every cut; balancing keeps the side in front (owner, 2027-01-02, 12:23 and 12:27)
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--enable-webgl', '--ignore-gpu-blocklist', '--use-gl=swiftshader']); p = b.new_page(viewport=dict(width=1366, height=768)); errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.route('http**://**/*', lambda r: r.abort()); p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri()); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.wait_for_timeout(600)
    p.evaluate("""() => { HELP.set({on:false}); selArray.value = 'dipole'; S.spacingVal = 5; S.grid.on = true; S.grid.n = 3; rebuildSurvey(true); for(let i = 0; i < 3; i++){ gridGoto(i); S.electrodes.forEach(e => e.checked = true); S.scanIdx = S.readings.length; gridSaveLine(); } S.grid.show = 'all'; }""")
    G = "([full, ry]) => { S.fullBlock = full; const c = document.createElement('canvas'); c.width = 600; c.height = 400; const o = { ...S.grid, keep:true, view:'cut', ry, rx:.5, cx:0, cy:0, cz:0, pts:[], pt:null }; let n = 0; const f = plainGround; plainGround = (...a) => { n++; return f(...a); }; drawGrid3D(c.getContext('2d'), 600, 400, o); plainGround = f; const x = c.getContext('2d'), P = o._P, px = (...q) => { const v = P(...q); return [...x.getImageData(Math.round(v[0]), Math.round(v[1]), 1, 1).data].slice(0, 3); }, back = px => Math.max(...px) < 60; const y = Math.cos(ry) < 0 ? 1 : 0, s = Math.sin(ry) < 0 ? 1 : 0; return { n, hole:[px(.06, y, .8), px(.94, y, .8), px(s, .4, .6)].filter(back).length, side:px(s, .4, .6) }; }"
    for ry in (-.7, .7, 2.4, -2.4):
        a = p.evaluate(G, [False, ry]); ok(f'turned {ry}: no hole', a['n'] == 3 and a['hole'] == 0, a); a2 = p.evaluate(G, [True, ry]); ok(f'turned {ry}: filled on request', max(a2['side']) - min(a2['side']) > 70, a2)
    ok('the values themselves are not filled', p.evaluate("gridVolume().d.some(isNaN)")); p.evaluate("S.fullBlock = false; setScreen('ground')"); p.wait_for_timeout(1500)
    for name, js in {'all lines':"S.grid.show = 'all'; S.ctY = .5", 'all lines, cut behind the middle':"S.grid.show = 'all'; S.ctY = .9", 'one line':"S.grid.show = 'line'; S.ctY = .5", 'one line, cut behind it':"S.grid.show = 'line'; S.ctY = .9", 'cut from above':"S.ctY = .5; S.volSliceZ = .6", 'seen from behind':"S.volSliceZ = 1; GROUND.turn(3, .3)", 'no square':"S.grid.on = false; GROUND.turn(0, .3)", 'no square, cut':"S.ctY = .9"}.items():
        r = p.evaluate("js => { eval(js); window.B = 0; const f = ball3D; ball3D = (...a) => { B++; return f(...a); }; const Sc = GROUND.scene(1000, 600, '3d'), c = document.createElement('canvas'); c.width = 1000; c.height = 600; GROUND.draw(false); ball3D = f; return B; }", js); ok('electrodes are seen: ' + name, r >= 16, r)
    for a, w in ((.3, 0), (2.9, 1)):
        ok(f'balanced from {a}: the same side stays in front', p.evaluate("([a, w]) => { S.miniMode = '3d'; S.rotY = a; S.rotX = .5; levelShape('mini'); return Math.abs(S.rotY - (w ? Math.PI : 0)) < .01; }", [a, w]))
    w = p.evaluate("() => { S.grid.on = true; gridShowLine(0); const a = GROUND.scene(1000, 600, '3d'), one = a.B[1] * (a.k.hi[1] - a.k.lo[1]), w1 = blockWidthM(); gridShowAll(); const b = GROUND.scene(1000, 600, '3d'); return [one, b.B[1] * (b.k.hi[1] - b.k.lo[1]), b.k.lo[1], b.k.hi[1], w1, gridGapM(), a.B[1]]; }")
    ok('realistic ground: three lines, three times the width, nothing cut away', abs(w[1] / w[6] - 3) < .05 and w[2] == 0 and w[3] == 1 and abs(w[4] - w[5]) < .01, w)
    for m in ('ct3', 'mr3', 'xr3'):
        q = p.evaluate("m => { const c = document.createElement('canvas'), W = []; c.style.cssText = 'position:fixed;width:700px;height:420px;left:0;top:0'; document.body.append(c); CT.turnTo(1.57, .2); for(const f of [() => gridShowLine(0), () => gridShowAll()]){ f(); S.calOn = true; CT.draw3(c, true, m); const L = c._ct3f.find(q => q.k === 'x').L; const x = L.map(v => v.x), y = L.map(v => v.y); W.push((Math.max(...x) - Math.min(...x)) / (Math.max(...y) - Math.min(...y))); } c.remove(); return W; }", m); ok(m + ': three lines, three times the width', 2.3 < q[1] / q[0] < 3.5, q)
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
