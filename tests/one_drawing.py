# The map and the drawing under it are one drawing: same measured ground, colours, lines, cuts and opacity, and each turns and goes 2D / 3D by itself (owner, 2026-12-31)
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--enable-webgl', '--ignore-gpu-blocklist', '--use-gl=swiftshader']); p = b.new_page(viewport=dict(width=1366, height=768)); errs = []
    p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.wait_for_timeout(900)
    if p.evaluate('MAP_OFF'): print('no WebGL here: map part not tried'); raise SystemExit(0)
    def do(js, ms=350): p.evaluate(js); p.wait_for_timeout(ms)
    WIDE = """() => { const c = document.getElementById('geoDepthCanvas'), x = c.getContext('2d'), k = c.width / SCR.rect(c).width, box = document.getElementById('map').getBoundingClientRect(), r = c.getBoundingClientRect(); // electrodes with colour just below them
      return S.electrodes.map(e => { const g = map.project([e.lon, e.lat]), l = drawGeoDepthOverlay.lift?.(S.electrodes.indexOf(e)) || [0, 0], q = { x:g.x + l[0], y:g.y + l[1] + 7 }, f = r.width / c.width; for(const d of [5, 8, 11, 14]){ const X = Math.round((box.left + q.x - r.left) / f), Y = Math.round((box.top + q.y + d - r.top) / f); if(X < 0 || Y < 0 || X >= c.width || Y >= c.height) return 'out'; const v = x.getImageData(X, Y, 1, 1).data; if(v[3] > 60 && Math.max(v[0], v[1], v[2]) - Math.min(v[0], v[1], v[2]) > 70) return 1; } return 0; }); }"""
    do("HELP.set({on:false}); S.azDeg = 90; selArray.value = 'dipole'; rebuildSurvey(true)", 1200)
    do("S.scanIdx = Math.round(S.readings.length * .36); setMiniMode('2d'); drawAllMapLayers()", 1300)
    w = p.evaluate(WIDE); m = p.evaluate("S.electrodes.map((e, i) => [.03, .06, .09].some(z => isCellMeasured(i / (S.count - 1), z)) ? 1 : 0)"); ok('36% of the survey: colour on the map where the section has it (the survey follows the array along the line)', 3 <= sum(m) < 16 and sum(a != b for a, b in zip(w, m)) <= 2, (w, m))
    do("S.scanIdx = S.readings.length; drawMiniSection(); drawAllMapLayers()"); w = p.evaluate(WIDE); ok('the finished survey: colour along the whole line', w[1:-1].count(1) >= 12, w)
    ok('no second drawing on the map', p.evaluate("!drawAllMapLayers.toString().includes('heatFeatures.push')"))
    r = p.evaluate("""() => { const T = sectionTexture(), x = T.getContext('2d', {willReadFrequently:true}), c = document.getElementById('miniSecCanvas'), y = c.getContext('2d'), P = c._plot, k = c.width / SCR.rect(c).width, o = []; S.calOn = false; drawMiniSection(); const T2 = sectionTexture(), x2 = T2.getContext('2d');
      for(const [u, z] of [[.3, .12], [.5, .2], [.64, .3], [.7, .22]]){ const a = [...x2.getImageData(Math.round(u * T2.width), Math.round(z * T2.height), 1, 1).data].slice(0, 3), X = Math.round((c._plot.pl + u * c._plot.gw) * k), Y = Math.round((c._plot.pt + z * c._plot.gh) * k); let m = 999; for(const d of [0, -4, 4]){ const b = y.getImageData(X + d, Y, 1, 1).data; m = Math.min(m, Math.max(...a.map((v, i) => Math.abs(v - b[i])))); } o.push(m); } /* a white point of a reading can lie on the place itself */ S.calOn = true; return o; }""")
    ok('same colours in both', max(r) < 26, r)
    a = p.evaluate("(sectionTexture(), _secKey)"); do("S.calX1 = .2; S.calZ1 = .1; S.calX2 = .5; S.calZ2 = .6; S.calX = .4; drawMiniSection()"); ok('lines, start and end reach the map', p.evaluate("(sectionTexture(), _secKey)") != a)
    do("S.scanIdx = S.readings.length; setMiniMode('3d'); toggleMap3D()", 1300)
    y = p.evaluate("[S.rotY, S.rotX, map.getPitch(), map.getBearing(), S.azDeg]")
    ok('the map tilts, the block stays as it was', y[2] > 50 and y[1] == .12 and y[0] == 0, y)
    do("map.jumpTo({ bearing:40 })"); z = p.evaluate('S.rotY'); ok('map turned 40°: the block stays', z == y[0], (y[0], z))
    do("S.rotY += .5; drawMiniSection()"); m = p.evaluate('[map.getBearing(), map.getPitch()]'); ok('block turned by hand: the map stays', abs(m[0] - 40) < .01 and abs(m[1] - y[2]) < .01, m)
    ok('each has its own mode', p.evaluate("(setMiniMode('2d'), S.ugStyle) === '3d' && (setUndergroundStyle('2d'), setMiniMode('3d'), S.ugStyle) === '2d' && (setUndergroundStyle('3d'), true)"))
    n = "(() => { drawGeoDepthOverlay(); const c = document.getElementById('geoDepthCanvas'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for(let i = 3; i < d.length; i += 16) if(d[i] > 40) n++; return n; })()"
    f = p.evaluate(n); do("S.volSliceX = .4; drawMiniSection()"); g = p.evaluate(n); ok('a cut of the block cuts it on the map', g < f * .8, (f, g))
    p.evaluate('S.volSliceX = 1'); f = p.evaluate(n); p.evaluate('S.volSliceZ = .4'); g = p.evaluate(n); ok('a cut of the depth too', g < f * .8, (f, g)); p.evaluate('S.volSliceZ = 1')
    # start and end lines are pulled with the pointer, in the section and in the block
    def pull(n, dx, dy=0, on='tab'):
        x, y = p.evaluate("([n, on]) => { const c = document.getElementById('miniSecCanvas'), g = c._grab.find(g => g.n === n), r = c.getBoundingClientRect(), k = r.width / SCR.rect(c).width; return [r.left + g[on][0] * k, r.top + g[on][1] * k]; }", [n, on]); p.mouse.move(x, y); p.mouse.down(); p.mouse.move(x + dx / 2, y + dy / 2); p.mouse.move(x + dx, y + dy); p.mouse.up(); p.wait_for_timeout(200)
    C = '[S.calX1, S.calZ1, S.calX2, S.calZ2, S.calX, S.calZ, S.rotY]'
    for m in ('2d', '3d'):
        do(f"setMiniMode('{m}'); S.flipLR = false; S.calOn = true; S.calX1 = .3; S.calZ1 = .2; S.calX2 = .6; S.calZ2 = .5; S.calX = .45; S.calZ = .4; drawMiniSection()"); a0 = p.evaluate(C); pull(1, -60); a1 = p.evaluate(C); pull(2, 60); a2 = p.evaluate(C)
        same = lambda a, b, k: all(abs(a[i] - b[i]) < 1e-9 for i in k); ok(m + ': start line pulled, nothing else moves', abs(a1[0] - a0[0]) > .02 and same(a0, a1, (1, 2, 3, 4, 5, 6)), (a0, a1)); ok(m + ': end line too', abs(a2[2] - a1[2]) > .02 and same(a1, a2, (0, 1, 3, 4, 5, 6)), (a1, a2))
    do("setMiniMode('2d')"); a0 = p.evaluate(C); pull(2, 0, 20, 'pt'); a1 = p.evaluate(C); ok('its round point changes the depth', a1[3] > a0[3] + .02, (a0, a1))
    do("S.calX = S.calX1; S.calZ = S.calZ1; drawMiniSection()"); pull(1, 80, 0, 'pt'); a2 = p.evaluate(C); ok('X/Z crossing on top of the start: the crossing moves', a2[0] == a1[0] and a2[4] > a1[0] + .02, (a1, a2))
    do("setMiniMode('3d')"); ok('one opacity', p.evaluate("(setHeatOpacity(40), S.volAlpha)") == .4); ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
