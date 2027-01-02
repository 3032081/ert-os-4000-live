# The mouse on the map: a hand that moves it; after a press on the drawing a + that turns the map with the drawing (owner, 2027-01-02, 15:09)
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--enable-webgl', '--ignore-gpu-blocklist', '--use-gl=swiftshader']); p = b.new_page(viewport=dict(width=1366, height=900)); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri()); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.wait_for_timeout(900)
    if p.evaluate('MAP_OFF'): print('no WebGL here: not tried'); raise SystemExit(0)
    for name, js in (('one line', "S.grid.on = false; rebuildSurvey(true); S.scanIdx = S.readings.length"), ('whole square', "S.grid.on = true; S.grid.n = 4; rebuildSurvey(true); for(let i = 0; i < 4; i++){ gridGoto(i); S.electrodes.forEach(e => e.checked = true); S.scanIdx = S.readings.length; gridSaveLine(); } S.grid.show = 'all'")):
        p.evaluate("() => { MAP_TURN.set(false); HELP.set({on:false}); selArray.value = 'dipole'; S.spacingVal = 5; S.ugStyle = '3d'; " + js + "; const m = S.electrodes[S.count >> 1]; map.jumpTo({ center:[m.lon, m.lat], zoom:18.2, pitch:55, bearing:S.azDeg - 60 }); drawAllMapLayers(); }"); p.wait_for_timeout(500)
        Q = """() => { const c = geoDepthCanvas, r = SCR.rect(c), k = c.width / r.width, x = c.getContext('2d'), m = document.getElementById('map').getBoundingClientRect(), free = (X, Y) => document.elementFromPoint(m.left + X, m.top + Y)?.closest('.maplibregl-canvas-container') && !document.elementFromPoint(m.left + X, m.top + Y).closest('.maplibregl-marker'); let i = null, o = null; for(let Y = 60; Y < r.height - 60; Y += 9) for(let X = 260; X < r.width - 260; X += 9){ if(!free(X, Y)) continue; const a = x.getImageData(X * k, Y * k, 1, 1).data[3]; if(a > 200) i = i || [X + m.left, Y + m.top]; else if(!a) o = o || [X + m.left, Y + m.top]; } return [i, o]; }"""; q = p.evaluate(Q)
        cam = "(() => { const c = map.getCenter(); return [map.getBearing(), map.getPitch(), c.lng, c.lat]; })()"; cur = "getComputedStyle(document.querySelector('.maplibregl-canvas-container')).cursor"
        def drag(at, dx, dy): p.mouse.move(*at); p.mouse.down(); p.mouse.move(at[0] + dx / 2, at[1] + dy / 2); p.mouse.move(at[0] + dx, at[1] + dy); p.mouse.up(); p.wait_for_timeout(500)
        a = p.evaluate(cam); ok(name + ': first a hand', p.evaluate(cur) == 'grab'); drag(q[1], 60, 20); c = p.evaluate(cam); ok(name + ': the hand moves the map and does not turn it', abs(c[0] - a[0]) < .01 and abs(c[1] - a[1]) < .01 and abs(c[2] - a[2]) + abs(c[3] - a[3]) > 1e-7, (a, c)); drag(q[1], -60, -20); p.wait_for_timeout(700)
        p.wait_for_timeout(900); q = p.evaluate(Q); p.mouse.click(*q[0]); p.wait_for_timeout(500); ok(name + ': a press on the drawing makes it a +', p.evaluate(cur) == 'crosshair' and p.evaluate('MAP_TURN.isOn()'))
        G = "(() => { const q = gridWhole() ? gridLL(gridLen() / 2, gridWid() / 2) : S.electrodes[S.count >> 1], a = map.project([q.lon, q.lat]); return [a.x, a.y]; })()"; a = p.evaluate(cam); g = p.evaluate(G); drag(q[0], 80, -30); c = p.evaluate(cam); h = p.evaluate(G); ok(name + ': then a pull turns and tilts', 30 < c[0] - a[0] < 50 and 8 < c[1] - a[1] < 13, (a, c)); ok(name + ': about its own middle', abs(g[0] - h[0]) < 3 and abs(g[1] - h[1]) < 3, (g, h))
        p.keyboard.press('Escape'); p.wait_for_timeout(150); ok(name + ': Esc gives the hand back', p.evaluate(cur) == 'grab')
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
