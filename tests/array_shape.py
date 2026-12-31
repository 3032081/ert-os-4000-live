# The drawing follows the array: A, B, M, N on the line, the dot of the section and the numbers are one reading; the frame is the ground this array reaches
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); errs = []
    p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.wait_for_timeout(800)
    seen = {}
    for arr in ['wenner', 'wenner_beta', 'wenner_gamma', 'schlum', 'dipole', 'gradient', 'pole_dipole', 'pole_pole', 'reciprocal', 'full_matrix']:
        r = p.evaluate("""a => { selArray.value = a; rebuildSurvey(false); const o = {}, n = S.readings.length;
          o.out = S.readings.filter(d => !inShape(d.xN, d.zN)).length; // every reading is inside its shape
          S.scanIdx = n; const T = arrayShape(), z = T[T.length - 1]; o.wide = z[2] - z[1]; o.top = [T[0][1], T[0][2]];
          o.corner = isCellMeasured(.02, .9); o.shape = T.map(q => q.map(v => v.toFixed(2)).join()).join('|');
          S.scanIdx = Math.floor(n / 2); S.scanning = true; const q = S.readings[S.scanIdx]; drawAllMapLayers(); drawFieldSide(); drawMiniSection();
          o.pins = [...document.querySelectorAll('.epin.active-tx')].map(e => +e.textContent).sort((x, y) => x - y).join(); o.want = [q.a, q.b, q.m, q.n].filter(Boolean).sort((x, y) => x - y).join();
          o.live = liveReading() === q; const P = document.getElementById('miniSecCanvas')._plot; o.place = Math.abs((P.pl + q.xN * P.gw) - (P.pl + ((q.x / spM()) / (S.count - 1)) * P.gw));
          S.scanning = false; S.scanIdx = 0; return o; }""", arr)
        ok(f'{arr}: every reading inside the frame', r['out'] == 0, r['out'])
        ok(f'{arr}: the pins are the reading of the section', r['pins'] == r['want'] and r['live'] and r['place'] < 1, (r['pins'], r['want'], r['place']))
        ok(f'{arr}: ground beside the deepest readings is not coloured', not r['corner'], r['wide'])
        seen[arr] = r['shape']
    ok('different arrays, different shapes', len({seen[k] for k in ['wenner', 'schlum', 'dipole', 'gradient', 'pole_dipole', 'pole_pole']}) == 6)
    r = p.evaluate("""() => { const m = map.project([S.electrodes[8].lon, S.electrodes[8].lat]), c = document.getElementById('miniSecCanvas'), P = c._plot, k = c.getBoundingClientRect();
      drawMiniSection(); return [m.x + document.getElementById('map').getBoundingClientRect().left, k.left + (c._plot.pl + 8 / 15 * c._plot.gw) * k.width / SCR.rect(c).width]; }""")
    ok('electrode 9 of the section stands under electrode 9 of the line', abs(r[0] - r[1]) < 3, r)
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
