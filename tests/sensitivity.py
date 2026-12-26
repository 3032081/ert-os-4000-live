"""Sensitivity maps of the arrays book. Run from any folder: python3 tests/sensitivity.py
1. The map summed along the line must give the published depth function of Edwards (1977) / Roy and Apparao (1971) at every depth, and the part above the
   median depth must be one half. 2. The 3D formula, written again here and integrated by another method, gives the same values. 3. Exchanging the pairs
   changes nothing. 4. The statements beside each map are true. 5. The maps are in the book, in both languages.
Source and limits: docs/science/sensitivity.md. Uniform ground only; not real ground. Exit code 1 = failed."""
import asyncio, math, pathlib, sys
from playwright.async_api import async_playwright
APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info)
    if not ok: bad.append(name)
def terms(q): return [(g, c, p) for g, c, p in ((1, q[0], q[2]), (-1, q[1], q[2]), (-1, q[0], q[3]), (1, q[1], q[3])) if c is not None and p is not None]
def depth_function(q, z): t = terms(q); return 4 * z * sum(g / ((c - p) ** 2 + 4 * z * z) ** 1.5 for g, c, p in t) / sum(g / abs(c - p) for g, c, p in t)
def strip(q, x, z): # written again from the 3D formula: y from 0 to infinity by y = sinh(t), trapezoid
    t = terms(q); s = 0; h = .01
    for i in range(1400):
        y = math.sinh(i * h); w = math.cosh(i * h) * h * (.5 if i == 0 else 1)
        for g, c, p in t: s += w * g * ((x - c) * (x - p) + y * y + z * z) / (((x - c) ** 2 + y * y + z * z) * ((x - p) ** 2 + y * y + z * z)) ** 1.5
    return 2 * s / (4 * math.pi ** 2) * 2 * math.pi / sum(g / abs(c - p) for g, c, p in t)
SUM = """([q,z])=>{const L=Math.max(...q.filter(v=>v!==null)),n=3000,T=10.5;let s=0;for(let i=0;i<=n;i++){const t=-T+2*T*i/n;s+=ERT_LIBRARY.sens2(q,L/2+L*Math.sinh(t)/50,z)*L*Math.cosh(t)/50}return s*2*T/n}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1366, 'height': 768}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort()); await pg.goto(APP)
        await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000)
        await pg.evaluate("enterApp('new_gps')"); await pg.wait_for_timeout(600)
        P = await pg.evaluate("ERT_LIBRARY.sensPos"); S = lambda q, pts: pg.evaluate("([q,p])=>p.map(([x,z])=>ERT_LIBRARY.sens2(q,x,z))", [q, pts])
        for k, q in P.items():
            L = max(v for v in q if v is not None); e = []
            for f in (.05, .1, .2, .5, 1):
                v, t = await pg.evaluate(SUM, [q, f * L]), depth_function(q, f * L)
                if abs(v - t) > 2e-3 * max(abs(t), .02): e.append((f, v, t))
            check(f'{k}: summed along the line gives the depth function', not e, e)
            pts = [(x * L, z * L) for x in (-.15, .13, .5, .77, 1.1) for z in (.0125, .1, .3)]; v = await S(q, pts); t = [strip(q, *a) for a in pts]
            check(f'{k}: same values as the 3D formula', all(abs(a - c) < 2e-3 * max(abs(c), .1 / L / L) for a, c in zip(v, t)), [(a, c) for a, c in zip(v, t)])
            r = await S([q[2], q[3], q[0], q[1]], pts); check(f'{k}: exchanged pairs give the same map', all(abs(a - c) < 1e-9 * max(1, abs(c)) for a, c in zip(v, r)))
            za = await pg.evaluate("q=>medianOf(arrTerms(...q.map(v=>v===null?0:v+1)))", q); n = 4000
            half = sum(depth_function(q, za * (i + .5) / n) for i in range(n)) * za / n; check(f'{k}: half of the signal above the dashed line', abs(half - .5) < 1e-3, half)
        async def at(k, *pts):
            q = P[k]; L = max(v for v in q if v is not None); return [v * L * L for v in await S(q, [(x, z * L) for x, z in pts])]
        w = await at('wenner', (1.5, .2), (1.2, .2), (1.8, .2), (1.5, .3), (.5, .02), (2.5, .02)); check('text: Wenner-Alpha flat under the middle, negative beside it', abs(w[1] / w[0] - 1) < .15 and abs(w[3] / w[0] - 1) > .4 and w[4] < 0 and w[5] < 0, w)
        w = await at('wenner_beta', (.5, .03), (2.5, .03), (1.5, .03), (1.5, .2)); check('text: Wenner-Beta', w[0] > w[3] > 0 and w[1] > w[3] and w[2] < 0, w)
        w = await at('wenner_gamma', (0, .3), (3, .3), (1.5, .3)); check('text: Wenner-Gamma deeper under the outer electrodes', w[0] > 1.5 * w[2] and w[1] > 1.5 * w[2], w)
        w = await at('schlum', (4.5, .1), (2.5, .03), (6.5, .03), (1, .1), (4.5, .2), (1, .2)); check('text: Wenner-Schlumberger', w[0] > w[3] and w[4] > w[5] and w[1] < 0 and w[2] < 0, w)
        w = await at('dipole', (.5, .15), (5.5, .15), (3, .1), (3, .03)); check('text: Dipole-Dipole under the pairs, negative between them', w[0] > 5 and w[1] > 5 and w[2] < 0 and w[3] < 0, w)
        w = await at('gradient', (2.5, .1), (8, .1), (2.5, .4)); check('text: Multi-Gradient near A is local and shallow', w[0] > 20 * abs(w[1]) and w[0] > 20 * abs(w[2]), w)
        w = await at('pole_dipole', (4.5, .1), (.5, .1), (2, .03), (2, .1)); check('text: Pole-Dipole', w[0] > 2 * abs(w[1]) and w[2] < 0 and w[3] < 0, w)
        w = await at('pole_pole', (.5, .1), (.5, .8), (-.5, .8)); check('text: Pole-Pole negative between A and M near the surface', w[0] < 0 < w[1], w)
        for l in ('ar', 'en'):
            R = await pg.evaluate("""async l=>{setLanguage(l);openModal('manual');const t=performance.now();ERT_LIBRARY.select('arrays');await new Promise(r=>setTimeout(r,300));const b=document.getElementById('libDocBody'),m=[...b.querySelectorAll('svg[data-sens]')];
              const o={n:m.map(x=>x.dataset.sens),ok:m.every(x=>{const r=x.getBoundingClientRect();return r.width>250&&r.height>90&&r.right<=innerWidth&&r.left>=0}),nan:/NaN|undefined/.test(b.innerHTML),wide:b.scrollWidth>b.clientWidth+1,size:b.innerHTML.length,print:ERT_LIBRARY.buildPrintableHtml(true).split('data-sens=').length-1};closeModal(true);return o}""", l)
            check(f'book ({l}): a map for each of the 8 arrays, inside the page, also in the printed copy', sorted(R['n']) == sorted(P) and R['ok'] and not R['nan'] and not R['wide'] and R['print'] == 8, R)
        ms = await pg.evaluate("()=>{const t=performance.now();ERT_LIBRARY.onSearch('ze');const a=performance.now()-t;ERT_LIBRARY.onSearch('');return a}"); print('     search in all books:', round(ms), 'ms')
        check('no page errors', not err, err); await b.close()
asyncio.run(main())
print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
