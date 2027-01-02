# Faults found by the second teams (Antigravity 1, 2, 5, 6 and ChatGPT b), 2027-01-02
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--enable-webgl', '--ignore-gpu-blocklist', '--use-gl=swiftshader']); p = b.new_page(viewport=dict(width=1280, height=720)); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri()); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.evaluate("HELP.set({on:false}); selArray.value = 'dipole'; rebuildSurvey(true); S.scanIdx = S.readings.length")
    ok('a reading left out: the ground is worked out again', p.evaluate("() => { const a = GROUND.volume(); tickReading(3, false); const b = GROUND.volume(), c = GROUND.volume(); tickReading(3, true); return a.rev !== b.rev && b.rev === c.rev; }"))
    r = p.evaluate("() => { const o = []; for(const d of [7.3, 11.1, 15, 21.7, 30]){ S.targetDepthM = d; const n = AVAIL.need(); for(const e of [-.06, -.04, 0, .04, .06]){ AVAIL.input(Math.round((n + e) * 100) / 100); const s = AVAIL.state(), t = document.getElementById('availTxt').textContent, q = [...t.matchAll(/[\\d.]+/g)].map(m => +m[0]); o.push([s.ok, q[1], q[2]]); } } AVAIL.input(0); return o; }")
    ok('free length: the words and the answer agree', all(x[0] == (x[1] <= x[2]) for x in r), [x for x in r if x[0] != (x[1] <= x[2])][:4])
    ok('the chosen soil is kept over the 180 degree line', p.evaluate("() => { const q = [S.startLat, S.startLon]; S.startLat = 0; S.startLon = 179.9999; BASE.hand('clay'); S.startLon = -179.9999; const k = BASE.key(); S.startLon = 170; const far = BASE.key(); [S.startLat, S.startLon] = q; BASE.clear(); return k === 'clay' && far === null; }"))
    p.evaluate("setScreen('ground')"); p.wait_for_timeout(60); ok('realistic ground: never an empty black place', p.evaluate("() => { const c = gwView, d = c.width > 2 ? c.getContext('2d').getImageData(c.width >> 1, c.height * .7 | 0, 1, 1).data : [99, 99, 99]; return Math.max(d[0], d[1], d[2]) > 45; }"))
    p.wait_for_timeout(2500); n = p.evaluate("""() => { const L = [], f = CanvasRenderingContext2D.prototype.strokeText; CanvasRenderingContext2D.prototype.strokeText = function(t, x, y){ if(/^[\\d.]+( ?[mم])?$/.test(String(t).replace(/[\\u200e\\u200f]/g, ''))) L.push([String(t), x, y, this.measureText(t).width / 2]); return f.apply(this, arguments); }; GROUND.turn(-.5, .42); GROUND.draw(false); CanvasRenderingContext2D.prototype.strokeText = f; const o = []; for(let i = 0; i < L.length; i++) for(let j = 0; j < i; j++) if(Math.abs(L[i][1] - L[j][1]) < L[i][3] + L[j][3] && Math.abs(L[i][2] - L[j][2]) < 9) o.push([L[i][0], L[j][0]]); return [L.length, o]; }""")
    ok('numbers of the rulers do not stand on each other', n[0] > 5 and not n[1], n)
    # Two faults found by ChatGPT b in the published version, 2027-01-02
    p.set_viewport_size(dict(width=390, height=844))
    for lang in ('ar', 'en'):
        p.evaluate("l => setLanguage(l)", lang); r = p.evaluate("""() => { const g = S.grid, keep = [g.on, g.n, g.lines, g.cur], ln = [], show = g.show; g.show = 'line'; g.on = true; g.n = 33; g.lines = Array.from({length:33}, (_, i) => i < 32 ? ln : null); g.cur = 0; gridBar(); const b = gridBar_el(), sq = b.querySelector('.sq-lines'); sq.querySelector('[data-line="32"]').scrollIntoView({inline:'center', block:'nearest'}); const x = sq.scrollLeft; g.cur = 32; gridBar(); const q = b.querySelector('.sq-lines'), e = q.querySelector('[data-line="32"]').getBoundingClientRect(), w = q.getBoundingClientRect(), seen = e.left >= w.left - 1 && e.right <= w.right + 1; g.cur = 0; gridBar(); const f = b.querySelector('.sq-lines').querySelector('[data-line="0"]').getBoundingClientRect(), first = f.left >= w.left - 1 && f.right <= w.right + 1; [g.on, g.n, g.lines, g.cur] = keep; g.show = show; gridBar(); return [Math.abs(x) > 50, seen, first]; function gridBar_el(){ return document.getElementById('gridBar'); } }""")
        ok(f'{lang}: the chosen line stays in view in the bar of 33 lines', all(r), r)
    r = p.evaluate("""async () => { const calls = [], go = new Function('map', 'MAP_OFF', 'SCR', 'S', 'electrodeMarkers', 'drawGeoDepthOverlay', showLift + liftPins + ';return liftPins')({ project:() => ({x:200, y:140}), getZoom:() => 19, easeTo:q => calls.push(q) }, false, { rect:() => ({ width:390, height:600 }) }, { electrodes:[{lat:33, lon:32}] }, [], {}), wait = () => new Promise(k => setTimeout(k, 40)); go(() => [0, -500]); go(null); await wait(); const none = calls.length; go(() => [0, -500]); await wait(); return [none, calls.length]; }""")
    ok('the map does not move after the piece is taken away', r == [0, 1], r)
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
