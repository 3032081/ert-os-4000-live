"""Published geometric factors and median depths against the program. Run from any folder: python3 tests/depth_table.py
1. Every value of the table of Edwards (1977) as printed by Loke (2015), and of Dahlin and Zhou (2006) for Multi-Gradient, against arrTerms / medianOf.
2. Two-layer ground (image series): with a tiny contrast and the boundary at the median depth, the apparent resistivity must lie half way between the layers.
   This does not use the depth formula, so it tests the formula itself. 3. The table shown in the library. 4. The error of remote electrodes.
Sources and limits: docs/science/k-depth.md. It does not test real ground, the simulated ground or the drawn section. Exit code 1 = failed."""
import asyncio, math, pathlib, sys
from playwright.async_api import async_playwright
APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info)
    if not ok: bad.append(name)
# n: (depth / a, depth / L, K for a = 1). None = not printed in the source as read
PUB = {
 'wenner': {1: (.519, .173, 6.2832)}, 'wenner_beta': {1: (.416, .139, 18.850)}, 'wenner_gamma': {1: (.594, .198, 9.4248)}, 'pole_pole': {1: (.867, None, 6.28319)},
 'dipole': {1: (.416, .139, 18.850), 2: (.697, .174, 75.398), 3: (.962, .192, 188.50), 4: (1.220, .203, 376.99), 5: (1.476, .211, 659.73), 6: (1.730, .216, 1055.6), 7: (1.983, .220, 1583.4), 8: (2.236, .224, 2261.9)},
 'schlum': {1: (.519, .173, 6.2832), 2: (.925, .186, 18.850), 3: (1.318, .189, 37.699), 4: (1.706, .190, 62.832), 5: (2.093, .190, 94.248), 6: (2.478, .191, 131.95), 7: (2.863, .191, 175.93), 8: (3.247, .191, 226.19), 9: (3.632, .191, 282.74), 10: (4.015, .191, 345.58)},
 'pole_dipole': {1: (.519, .260, 12.566), 2: (.925, .308, 37.699), 3: (1.318, .330, 75.398), 4: (1.706, .341, 125.66), 5: (2.093, .349, 188.50), 6: (2.478, .354, 263.89), 7: (2.863, .358, 351.86), 8: (3.247, .361, 452.39)},
 # the K printed for this array is twice the value of the superposition law (see k-depth.md): only its depths are compared
 'equatorial': {1: (.451, .319, None), 2: (.809, .362, None), 3: (1.180, .373, None), 4: (1.556, .377, None)}}
# Dahlin and Zhou (2006): (s, n) -> depth and K for a layout of length 1, A-B = (s + 2) a, first potential electrode n spacings from A
GRAD = {(9, 1): (.0481, 1.12), (9, 2): (.0897, 3.16), (9, 3): (.1347, 5.64), (9, 4): (.1743, 7.74), (9, 5): (.1902, 8.57), (18, 1): (.0261, .62), (18, 2): (.0471, 1.85), (18, 3): (.0683, 3.61), (18, 4): (.0909, 5.80),
        (18, 5): (.1150, 8.25), (18, 6): (.1397, 10.72), (18, 7): (.1626, 12.95), (18, 8): (.1804, 14.64), (18, 9): (.1900, 15.55)}
def quad(k, n): # A, B, M, N; 0 = remote
    return {'wenner': (1, 1+3*n, 1+n, 1+2*n), 'wenner_beta': (1+n, 1, 1+2*n, 1+3*n), 'wenner_gamma': (1, 1+2*n, 1+n, 1+3*n), 'pole_pole': (1, 0, 1+n, 0), 'dipole': (2, 1, n+2, n+3), 'schlum': (1, 2*n+2, n+1, n+2), 'pole_dipole': (1, 0, n+1, n+2)}[k]
def length(k, n): return math.hypot(n, 1) if k == 'equatorial' else max(quad(k, n)) - 1
def rho2(t, r1, r2, h): # apparent resistivity over two layers; t = [(sign, distance)]
    k = (r2 - r1) / (r2 + r1); v = 0
    for s, r in t: v += s * (1 / r + 2 * sum(k ** i / math.hypot(r, 2 * i * h) for i in range(1, 40)))
    return r1 * v / sum(s / r for s, r in t)
JS = "q=>{const t=arrTerms(...q);return {t,z:medianOf(t),k:2*Math.PI/t.reduce((s,[g,r])=>s+g/r,0)}}"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort()); await pg.goto(APP)
        await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000)
        await pg.evaluate("enterApp('new_gps')"); await pg.wait_for_timeout(600)
        terms = {}
        for k, rows in PUB.items():
            e = []
            for n, (za, zl, K) in rows.items():
                g = await pg.evaluate("n=>{const t=ERT_LIBRARY.offArrays.equatorial.d(n);return {t,z:medianOf(t),k:2*Math.PI/t.reduce((s,[g,r])=>s+g/r,0)}}", n) if k == 'equatorial' else await pg.evaluate(JS, list(quad(k, n)))
                terms[k, n] = g
                if abs(g['z'] - za) > .0015: e.append((n, 'depth/a', za, g['z']))
                if zl and abs(g['z'] / length(k, n) - zl) > .0011: e.append((n, 'depth/L', zl, g['z'] / length(k, n)))
                if K and abs(g['k'] / K - 1) > .0005: e.append((n, 'K', K, g['k']))
            check(f'published table, {k}: {len(rows)} levels', not e, e)
        e = []
        for (s, n), (z, K) in GRAD.items():
            g = await pg.evaluate(JS, [1, s + 3, n + 1, n + 2]); L = s + 2; terms[f'gradient {s}', n] = g
            if abs(g['z'] / L - z) > .0004 or abs(g['k'] / L - K) > .006: e.append((s, n, z, g['z'] / L, K, g['k'] / L))
        check(f'published table, Multi-Gradient: {len(GRAD)} positions', not e, e)
        e = [(k, v) for k, g in terms.items() for v in [(rho2(g['t'], 100, 100.01, g['z']) - 100) / .01] if abs(v - .5) > .001]
        check('two layers: boundary at the median depth gives half of the change', not e, e)
        e = [(k, h, v) for k, g in terms.items() for h in [g['z'] * 500] for v in [rho2(g['t'], 100, 400, h)] if abs(v / 100 - 1) > .01]
        check('two layers: very thick top layer gives the top resistivity', not e, e)
        # equatorial and square: printed formulas of the library against the superposition law
        w = await pg.evaluate("[1,2,3,4].map(n=>2*Math.PI/ERT_LIBRARY.offArrays.equatorial.d(n).reduce((s,[g,r])=>s+g/r,0))")
        check('equatorial: K of the library formula', all(abs(math.pi * R * math.hypot(R, 1) / (math.hypot(R, 1) - R) / v - 1) < 1e-9 for R, v in zip((1, 2, 3, 4), w)), w)
        check('equatorial with R = a is the square array', abs(w[0] - 2 * math.pi / (2 - math.sqrt(2))) < 1e-9, w[0])
        check('equatorial: the K printed in the source is twice this', all(abs(p / v - 2) < .001 for p, v in zip((21.452, 119.03, 367.31, 841.75), w)), w)
        # the half-way depth is the only one: the share of the signal from above never comes back to one half
        m = await pg.evaluate("""()=>{const o=[];for(const N of [16,64])for(const k of Object.keys(ERT_LIBRARY.arrays)){const seen={};arrayQuads(k,N).forEach(q=>{const t=arrTerms(q.a,q.b,q.m,q.n),id=JSON.stringify(t);if(seen[id])return;seen[id]=1;
          const G=t.reduce((s,[g,r])=>s+g/r,0),R=3*Math.max(...t.map(x=>x[1]));let c=0,was=-.5;for(let i=1;i<=1500;i++){const z=R*(i/1500)**2,v=t.reduce((s,[g,r])=>s+g*(1/r-1/Math.hypot(r,2*z)),0)/G-.5;if(v*was<0)c++;was=v}if(c!==1)o.push([k,N,id,c])})}return o}""")
        check('median depth is unique for every reading of every array', not m, m[:5])
        # table in the library
        rows = await pg.evaluate("ERT_LIBRARY.depthRows()"); R = {r[0]: r for r in rows}; e = []
        for k, pub in PUB.items():
            for n, v in zip((1, 2, 3, 4, 6), R[k][2:7]):
                if n in pub and abs(v - pub[n][0]) > .0015: e.append((k, n, v))
            if 6 in pub and abs(R[k][7] - pub[6][1]) > .0011: e.append((k, 'L', R[k][7]))
        for k in ('wenner', 'wenner_beta', 'wenner_gamma', 'pole_pole'): e += [(k, n, v) for n, v in zip((1, 2, 3, 4, 6), R[k][2:7]) if abs(v / n - R[k][2]) > .001]
        for n, v in zip((1, 2, 3, 4, 6), R['square_array'][2:7]): e += [('square', n, v)] if abs(v / n - .451) > .001 else []
        check('library table agrees with the published one', not e and len(rows) == 9, (e, len(rows)))
        for l in ('ar', 'en'):
            t = await pg.evaluate("l=>{setLanguage(l);return ERT_LIBRARY.toText(ERT_LIBRARY.docs.find(d=>d.id==='arrays'))}", l); check(f'library page shows the table ({l})', all(x in t for x in ('0.867', '1.730', '2.478', '0.594')) and 'NaN' not in t)
        # remote electrodes of Pole-Pole on opposite sides, A-M = 1: error of K = 2 pi AM
        def pp(f): return abs(1 / 1 - 2 / math.hypot(.5, f) + 1 / (2 * f) - 1)
        check('Pole-Pole: 20 times gives about 7.5 %, 30 times about 5 %', abs(pp(20) - .075) < .001 and abs(pp(30) - .05) < .001, (pp(20), pp(30)))
        # Pole-Dipole, B at right angles from the middle at 5 line lengths, 16 electrodes
        w = max(abs(1 / math.hypot(m - 7.5, 75) - 1 / math.hypot(m - 6.5, 75)) / (1 / (m - a) - 1 / (m + 1 - a)) for a in range(15) for m in range(a + 1, 15))
        check('Pole-Dipole: B at right angles at 5 line lengths gives less than 1 %', w < .01, w)
        await b.close()
asyncio.run(main())
print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
