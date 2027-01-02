# The drawing on the map is a piece cut out of the ground that stands on it, as high as it is deep, with its electrodes on top; of a square the whole block or one line (owner, 2027-01-02, 12:03)
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--enable-webgl', '--ignore-gpu-blocklist', '--use-gl=swiftshader']); p = b.new_page(viewport=dict(width=1366, height=900)); errs = []
    p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.wait_for_timeout(900)
    if p.evaluate('MAP_OFF'): print('no WebGL here: map part not tried'); raise SystemExit(0)
    def do(js, ms=300): p.evaluate("() => { " + js + " }"); p.wait_for_timeout(ms)
    LOOK = "const m = S.electrodes[S.count >> 1]; map.jumpTo({ center:[m.lon, m.lat], zoom:19, pitch:%d, bearing:S.azDeg - 50 }); drawAllMapLayers();"
    INFO = """() => { const c = geoDepthCanvas, r = SCR.rect(c), k = c.width / r.width, x = c.getContext('2d'), px = (X, Y) => [...x.getImageData(Math.round(X * k), Math.round(Y * k), 1, 1).data], e = S.electrodes, n = e.length, P = e.map(q => map.project([q.lon, q.lat])), L = e.map((q, i) => (drawGeoDepthOverlay.lift || (() => [0, 0]))(i)), mid = n >> 1;
      const a = map.project(offsetLLxy(0)), M = electrodeMarkers[mid].getElement().getBoundingClientRect(), m = document.getElementById('map').getBoundingClientRect();
      return { lift:L.map(q => q[1]), high:px(P[mid].x + L[mid][0], P[mid].y + L[mid][1] + 26), far:px(P[0].x - 120, P[0].y + 90), pin:[M.left + M.width / 2 - m.left - P[mid].x - L[mid][0], M.top + M.height / 2 - m.top - P[mid].y - L[mid][1]], under:c.parentElement.classList.contains('maplibregl-canvas-container') }; }""".replace("const a = map.project(offsetLLxy(0)), M", "const M")
    do("HELP.set({on:false}); selArray.value = 'dipole'; S.spacingVal = 5; rebuildSurvey(true); S.scanIdx = S.readings.length; S.ugStyle = '3d'; S.flipped = false;" + LOOK % 60)
    i = p.evaluate(INFO); ok('3D: every electrode stands above its place', max(i['lift']) < -30, i); ok('its pin is there', abs(i['pin'][0]) < 2 and abs(i['pin'][1]) < 2, i['pin']); ok('the drawing is under the pins', i['under']); ok('the piece is solid', i['high'][3] > 240, i['high'])
    d0 = -min(i['lift']); do("window.T0 = S.targetDepthM;"); do("S.targetDepthM = effDepth() / 2; drawGeoDepthOverlay()"); d1 = -min(p.evaluate(INFO)['lift']); z = p.evaluate('effDepth()'); ok('half the depth: half the height', d1 < d0 * .7, (d0, d1, z)); do("S.targetDepthM = T0; drawGeoDepthOverlay()")
    do("S.ugStyle = '2d';" + LOOK % 60); i = p.evaluate(INFO); ok('2D: stands too', max(i['lift']) < -30 and i['high'][3] > 240, i)
    do(LOOK % 0); i = p.evaluate(INFO); ok('map flat: the section rises above the line', max(i['lift']) < -30, i)
    do("S.scanIdx = 0; drawAllMapLayers()"); i = p.evaluate(INFO); ok('nothing measured: the electrodes are on the map', max(map(abs, i['lift'])) == 0 and abs(i['pin'][1]) < 2, i)
    do("S.scanIdx = S.readings.length; S.ugStyle = '3d'; S.flipped = true;" + LOOK % 76); i = p.evaluate(INFO); ok('turned over: it hangs under the map as before', max(map(abs, i['lift'])) == 0, i['lift']); do("S.flipped = false")
    do("S.grid.on = true; S.grid.n = 5; rebuildSurvey(true); for(let i = 0; i < 5; i++){ gridGoto(i); S.electrodes.forEach(e => e.checked = true); S.scanIdx = S.readings.length; gridSaveLine(); }" + LOOK % 60, 500)
    N = "() => { let n = 0; const f = drawGrid3D; drawGrid3D = (...a) => { n++; return f(...a); }; drawGeoDepthOverlay(); drawGrid3D = f; return [n, !!gridWhole()]; }"
    p.evaluate("S.grid.show = 'all'; drawAllMapLayers()"); p.wait_for_timeout(300); a = p.evaluate(N); ok('square: the whole block stands on the map', a == [1, True], a)
    F = "() => { const c = geoDepthCanvas, d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for(let i = 3; i < d.length; i += 16) if(d[i] > 200) n++; return [drawGeoDepthOverlay.hit?.length || 0, n, S.grid.cur]; }"
    for name, js, pitch in (('flat map', "S.ugStyle = '3d'", 0), ('2D on the tilted map', "S.ugStyle = '2d'", 60)):
        do("S.grid.show = 'all'; " + js + ";" + LOOK % pitch); q = p.evaluate(F); ok(name + ': the section of every line stands there', q[0] == 5 * 240 and q[1] > 2000, q); p.screenshot(path=f'/tmp/pv/m{pitch}.png')
        r = p.evaluate("() => { const H = drawGeoDepthOverlay.hit, h = H[H.length - 130], m = h[1].reduce((a, v) => [a[0] + v[0] / 4, a[1] + v[1] / 4], [0, 0]); LINK.onMap({ point:{ x:m[0], y:m[1] } }); return [S.calX - h[4][0], S.calZ - h[4][2], S.grid.cur - h[4][1] * 4, gridWhole()]; }"); ok(name + ': a press takes its place and line', max(map(abs, r[:3])) < .01 and r[3], r)
    do("S.ugStyle = '3d'; S.grid.show = 'all';" + LOOK % 60); p.screenshot(path='/tmp/pv/m3.png')
    p.evaluate("gridShowLine(2)"); p.wait_for_timeout(300); a = p.evaluate(N); ok('square: one line alone when it is chosen', a == [0, False] and max(p.evaluate(INFO)['lift']) < -30, a)
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
