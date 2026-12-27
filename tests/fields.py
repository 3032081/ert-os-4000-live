"""Guide for each field of work (chapter 5 of the field manual) against calculation. Run from any folder: python3 tests/fields.py
1. The table of two grounds with the same readings is calculated again. 2. Its water row against a three-layer solution that does not use our model (Hankel integral).
3. The table of arrays: depth reached, line length, distance between lines. 4. The books in Arabic and English: warnings, sources, no number for water alone.
Study, sources and limits: docs/science/fields.md. Not tested: real ground. Exit code 1 = failed."""
import asyncio, math, sys
from playwright.async_api import async_playwright
from forward_model import APP, app, layers
bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, info, flush=True)
    if not ok: bad.append(name)
def three(r1, h1, r2, h2, r3): # potential x 2 pi for 1 A over three layers: rho1/r + 2 x integral of (T - rho1)/2 J0
    dl = .01; T = []
    for i in range(1, 1400):
        l = (i - .5) * dl; t = r3
        for r, h in ((r2, h2), (r1, h1)): u = math.tanh(l * h); t = (t + r * u) / (1 + t * u / r)
        T.append((l, t - r1))
    memo = {}
    def v(c, p):
        r = abs(c - p)
        if r not in memo: memo[r] = r1 / r + dl * sum(t * sum(math.cos(l * r * math.sin(math.pi * (j + .5) / 160)) for j in range(160)) / 160 for l, t in T if abs(t) > 1e-9 * r1)
        return memo[r]
    return v
diff = lambda p, q: [200 * abs(x - y) / (x + y) for x, y in zip(p, q)]
rms = lambda d: math.sqrt(sum(x * x for x in d) / len(d))
async def main():
    q = (1, 4, 2, 3); check('three layers with two equal ones = two layers', all(abs(app(q, three(300, 1.6, a, 1, b)) / app(q, layers(300, 20, h)) - 1) < 2e-3 for a, b, h in ((20, 20, 1.6), (300, 20, 2.6))))
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1366, 'height': 768}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort()); await pg.goto(APP)
        await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000); await pg.evaluate("enterApp('new_gps')")
        R = await pg.evaluate("""()=>{const Q=arrayQuads('full_matrix',16).map(q=>[q.a,q.b,q.m,q.n]);return {Q,t:ERT_LIBRARY.TWIN.map(([,name,,,g,h,r])=>({name,g,h,r,v:[g,h].map(([w,t,b,x,y])=>FWD.apparent((X,z)=>(!w||Math.abs(X-7.5)<w/2)&&z>t&&z<b?x:y,16,Q))}))}}""")
        for t in R['t']:
            u, v = t['v']; d = diff(u, v); now = [rms(d), max(d), min(u), max(u), min(v), max(v)]
            check(f"book table: {t['name']}", all(abs(x - y) <= (.051 if i < 2 else .51) for i, (x, y) in enumerate(zip(t['r'], now))), [round(x, 2) for x in now])
            check(f"  its two grounds differ by less than an error of 3% (RMS), and the target itself shows", rms(d) < 3 and max(diff(u, [t['g'][4]] * len(u))) > 20, round(max(diff(u, [t['g'][4]] * len(u)))))
        g, h = R['t'][2]['g'], R['t'][2]['h']; u, v = ([app(q, three(x[4], x[1], x[3], x[2] - x[1], x[4])) for q in R['Q']] for x in (g, h)); d = diff(u, v); e = max(diff(u, R['t'][2]['v'][0]) + diff(v, R['t'][2]['v'][1]))
        check('water row: independent three-layer solution gives the same readings and the same small difference', e < 5 and abs(rms(d) - R['t'][2]['r'][0]) < .5, [round(e, 2), round(rms(d), 2), round(max(d), 2)])
        check('water row: the two layers have the same thickness / resistivity (equivalence)', abs((g[2] - g[1]) / g[3] / ((h[2] - h[1]) / h[3]) - 1) < .01)
        F = await pg.evaluate("ERT_LIBRARY.fieldRows().map(r=>[...r.slice(0,3),...r.slice(3).map(o=>({...o,reach:arrayQuads(o.k,32).reach}))])")
        for r in F: check(f'array table: {r[0]}', all(o['a'] * o['reach'] >= r[1] and (o['a'] - .25) * o['reach'] < r[1] and o['L'] == 31 * o['a'] and o['k'] not in ('pole_dipole', 'pole_pole') for o in r[3:]) and r[3]['rec'] >= r[4]['rec'], [(o['k'], round(o['rec']), o['a'], o['L']) for o in r[3:]])
        for l in ('ar', 'en'):
            o = await pg.evaluate("""async l=>{setLanguage(l);openModal('manual');const o={};for(const k of ['field','analysis','operation']){ERT_LIBRARY.select(k);await new Promise(r=>setTimeout(r,300));const b=document.getElementById('libDocBody');
              o[k]={t:b.innerText,nan:/NaN|undefined|Infinity/.test(b.innerHTML),wide:b.scrollWidth>b.clientWidth+1,p:k==='field'?ERT_LIBRARY.buildPrintableHtml(true):''}}closeModal(true);return o}""", l)
            w = ('المقاومة لا تسمي المادة', 'لا تقل إن الأرض آمنة', 'فلا يوجد رقم واحد للماء', 'هذا الإصدار لا يقيسه', 'محاكاة من أرض افتراضية') if l == 'ar' else ('Resistivity does not name a material', 'Do not say that ground is safe', 'there is no one number for water', 'this version does not', 'are simulated from an assumed ground')
            check(f'field manual ({l}): warnings, also in print', all(x in o['field']['t'] and x in o['field']['p'] for x in w) and not o['field']['nan'] and not o['field']['wide'], [x for x in w if x not in o['field']['t'] or x not in o['field']['p']] + [o['field']['nan'], o['field']['wide']])
            check(f'interpretation book ({l}): sources under the table', 'CLU-IN' in o['analysis']['t'] and not o['analysis']['wide'] and not o['analysis']['nan'])
            check(f'operation book ({l}): no fixed limit for water', '<45' not in o['operation']['t'])
        check('no page errors', not err, err); await b.close()
if __name__ == '__main__':
    asyncio.run(main()); print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
