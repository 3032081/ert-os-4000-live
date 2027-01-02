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
    ok('numbers of the rulers do not stand on each other', n[0] > 5 and not n[1], n); ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
