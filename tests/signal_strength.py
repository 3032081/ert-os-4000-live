"""Expected signal of every array, against published values and known solutions. Run from any folder: python3 tests/signal_strength.py
1. Signal relative to Wenner-Alpha: table 2.1 of Loke (2015) and table 1 of Dahlin and Zhou (2006). 2. Voltage of uniform ground from the potential of
   point electrodes, written again here, and from the two-layer image series with equal layers. 3. Contact of a stake: the equation of USDA RUS Bulletin
   1751F-802. 4. The sentences of the book. 5. The section is in the book and the printed copy, in both languages. 6. Current and voltage of the
   simulated readings stay inside docs/hardware-spec.md and give the apparent resistivity back.
Sources and limits: docs/science/signal.md. Uniform ground only; no real ground, noise or instrument. Exit code 1 = failed."""
import asyncio, math, pathlib, sys
from playwright.async_api import async_playwright
APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info)
    if not ok: bad.append(name)
N = (1, 2, 3, 4, 6); INF = 1e12
POS = {'wenner': lambda n: (0, 3*n, n, 2*n), 'wenner_beta': lambda n: (n, 0, 2*n, 3*n), 'wenner_gamma': lambda n: (0, 2*n, n, 3*n), 'schlum': lambda n: (0, 2*n+1, n, n+1),
       'dipole': lambda n: (1, 0, n+1, n+2), 'pole_dipole': lambda n: (0, INF, n, n+1), 'pole_pole': lambda n: (0, INF, n, -INF)}
# printed ratio to Wenner-Alpha of the same a (Loke 2015, table 2.1)
PUB = {('wenner', 1): 1, ('wenner_beta', 1): .3333, ('wenner_gamma', 1): .6667, ('dipole', 1): .3333, ('dipole', 6): .0060, ('schlum', 1): 1, ('pole_dipole', 1): .5, ('pole_pole', 1): 1}
def volt(q, rho, mA, h=None, r2=None): # mV; two layers when h is given
    a, b, m, n = q; k = 0 if h is None else (r2 - rho) / (r2 + rho)
    u = lambda c, p: 1 / abs(c - p) + 2 * sum(k ** i / math.hypot(c - p, 2 * i * h) for i in range(1, 60) if k)
    return rho * mA / (2 * math.pi) * (u(a, m) - u(b, m) - u(a, n) + u(b, n))
def depth(q): # half of the signal from above, by bisection
    a, b, m, n = q; T = [(1, abs(a-m)), (-1, abs(b-m)), (-1, abs(a-n)), (1, abs(b-n))]; G = sum(g / r for g, r in T); lo, hi = 0, 100
    for _ in range(80):
        z = (lo + hi) / 2
        if sum(g * (1 / r - 1 / math.hypot(r, 2 * z)) for g, r in T) / G < .5: lo = z
        else: hi = z
    return lo
near = lambda a, b, t=1e-4: abs(a / b - 1) < t
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1366, 'height': 768}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort()); await pg.goto(APP)
        await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000)
        await pg.evaluate("enterApp('new_gps')"); await pg.wait_for_timeout(600)
        a = await pg.evaluate("spM()"); R = {r[0]: r[1:] for r in await pg.evaluate("ERT_LIBRARY.sigRows()")}
        check('all seven arrays with a level are in the table', set(R) == set(POS), list(R))
        e = [(k, n, R[k][0][N.index(n)] / R['wenner'][0][0], v) for (k, n), v in PUB.items() if abs(R[k][0][N.index(n)] / R['wenner'][0][0] - v) > .00006]
        check('signal relative to Wenner-Alpha agrees with the published table', not e, e)
        e = [(k, n) for k in POS for i, n in enumerate(N) if not near(R[k][0][i], volt([x * a for x in POS[k](n)], 100, 30))]
        check('voltage of uniform ground at the present spacing', not e, e)
        e = [(k, n) for k in POS for i, n in enumerate(N) for z in [depth(POS[k](n))] if not near(R[k][1][i], volt([x * 30 / z for x in POS[k](n)], 100, 30)) or not near(volt([x * R[k][2][i] / z for x in POS[k](n)], 100, 30), 10)]
        check('voltage at 30 m depth, and exactly 10 mV at the greatest depth', not e, e)
        e = [(k, n) for k in POS for n in N if not near(volt([x * a for x in POS[k](n)], 100, 30, 5, 100), volt([x * a for x in POS[k](n)], 100, 30)) or not near(volt([x for x in POS[k](n)], 100, 30, 5000, 900), volt(POS[k](n), 100, 30), .01)]
        check('two layers: equal layers, and a very thick top layer, give the uniform voltage', not e, e)
        # Dahlin and Zhou (2006): relative signal for one length of layout, gradient s = 9
        g = lambda m: volt((0, 1, m / 11, (m + 1) / 11), 100, 30) / volt((0, 1, 1/3, 2/3), 100, 30)
        check('Multi-Gradient near A: 1.874 times Wenner-Alpha of the same length', near(g(1), 1.874, .003), g(1))
        z = [volt([x * 30 / depth(q) for x in q], 100, 30) for q in ((0, 11, 1, 2), (0, 11, 5, 6))]; check('text: Multi-Gradient at 30 m, 4.3 and 2.2 mV', abs(z[0] - 4.3) < .05 and abs(z[1] - 2.2) < .05, z)
        # contact of a stake: rho / (2 pi l) ln(294.3 l / d), d in cm
        s = await pg.evaluate("[30,100,300,1000,2000,5000].map(r=>[r,ERT_LIBRARY.stakeR(r),ERT_LIBRARY.stakeI(r,60),ERT_LIBRARY.stakeI(r,120)])")
        check('contact of a stake agrees with the published equation', all(near(R0, r / (2 * math.pi * .3) * math.log(294.3 * .3 / 1.2), 1e-3) for r, R0, *_ in s), s)
        check('current: Ohm, never above 100 mA', all(near(i, min(100, V / (2 * R0) * 1000)) and i <= 100 for r, R0, i6, i12 in s for V, i in ((60, i6), (120, i12))), s)
        lim = 120 / .1 / 2 / (s[1][1] / 100); check('text: above about 260 ohm-m the signal stops growing', abs(lim - 260) < 6 and near(s[3][0] * s[3][3], s[5][0] * s[5][3]), lim)
        check('text: error 5 % for 0.2 mV, 2 mV, 4 repeats', near(100 * .2 / (2 * 2), 5))
        # every reading of the present setting
        C = await pg.evaluate("Object.keys(ERT_LIBRARY.arrays).map(k=>[k,ERT_LIBRARY.sigCount(k),arrayQuads(k,S.count).map(q=>[q.a,q.b,q.m,q.n])])"); e = []
        for k, (n, lo, w10, w1), Q in C:
            v = [abs(volt([(x or (INF if i == 1 else -INF)) * a for i, x in enumerate(q)], 100, 30)) for q in Q]
            if n != len(v) or not near(lo, min(v)) or abs(w10 - sum(x < 10 for x in v)) or abs(w1 - sum(x < 1 for x in v)): e.append((k, n, lo, w10, w1, min(v)))
        check('counts of weak readings for every array', not e, e)
        # simulated readings
        for arr, cnt in (('full_matrix', '16'), ('dipole', '64'), ('pole_pole', '32')):
            r = await pg.evaluate("([a,c])=>{selArray.value=a;selCount.value=c;S.targetDepthM=500;rebuildSurvey();return S.readings.map(d=>[d.rho,d.k,d.v,d.i,d.arrTag])}", [arr, cnt])
            e = [x for x in r if not 5 <= x[3] <= 100 or x[2] <= 0 or abs(x[1] * x[2] / x[3] / x[0] - 1) > .02]
            check(f'simulated readings, {arr} {cnt}: 5 to 100 mA, and K V / I gives the resistivity', len(r) > 100 and not e, (len(r), e[:3]))
        for l in ('ar', 'en'):
            t = await pg.evaluate("""async l=>{setLanguage(l);openModal('manual');ERT_LIBRARY.select('arrays');await new Promise(r=>setTimeout(r,300));const b=document.getElementById('libDocBody');
              const o={t:b.innerText,nan:/NaN|undefined|Infinity/.test(b.innerHTML),wide:b.scrollWidth>b.clientWidth+1,p:ERT_LIBRARY.buildPrintableHtml(true)};closeModal(true);return o}""", l)
            w = ('قوة الإشارة: هل', 'لم يعتمدها مهندس', 'قِسه في موقعك') if l == 'ar' else ('can this reading be measured', 'not yet approved', 'measure it at your site')
            check(f'book ({l}): signal section, safety note and noise section, also in print', all(x in t['t'] and x in t['p'] for x in w) and not t['nan'] and not t['wide'], [x in t['t'] for x in w])
        check('no page errors', not err, err); await b.close()
asyncio.run(main())
print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
