"""Induced polarization (FWD.charge in index.html) against known solutions. Run from any folder: python3 tests/ip.py
1. Uniform ground gives its own chargeability. 2. Two layers (image series, also with no contrast in resistivity) and a vertical contact, eight arrays, 16 and 48
electrodes. 3. Reciprocity, scale, zero chargeability. 4. The table and the voltages of the arrays book are calculated again. 5. The book in Arabic and English.
Method, sources and limits: docs/science/ip.md. Not tested: another program, real ground. Exit code 1 = failed."""
import asyncio, math, sys
from playwright.async_api import async_playwright
from forward_model import APP, KEYS, layers, contact, app
bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, info, flush=True)
    if not ok: bad.append(name)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1366, 'height': 768}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort()); await pg.goto(APP)
        await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000); await pg.evaluate("enterApp('new_gps')")
        for N in (16, 48):
            Q = await pg.evaluate("([K,N])=>K.flatMap(k=>{const q=arrayQuads(k,N),s=Math.max(1,Math.floor(q.length/250));return q.filter((_,i)=>i%s===0).map(q=>[q.a,q.b,q.m,q.n])})", [KEYS, N])
            run = lambda r, e: pg.evaluate("([N,Q,r,e])=>FWD.charge(eval(r),eval(e),N,Q)", [N, Q, r, e])
            g = await run('()=>77', '()=>.123'); check(f'{N}: uniform ground gives its own chargeability', max(abs(v - .123) for v in g) < 1e-9)
            h = await pg.evaluate("N=>FWD.mesh(N,FWD.subOf(N)).z.reduce((a,b)=>Math.abs(b-2)<Math.abs(a-2)?b:a)", N)
            for r1, r2, e1, e2 in ((100, 100, .005, .15), (100, 10, .005, .15), (100, 1000, .005, .15), (100, 10, .03, .005), (300, 14, .1, .005), (100, 1000, .15, .005)):
                g = await run(f'(x,z)=>z<{h}?{r1}:{r2}', f'(x,z)=>z<{h}?{e1}:{e2}'); d = [1000 * (v - 1 + app(q, layers(r1, r2, h)) / app(q, layers(r1 / (1 - e1), r2 / (1 - e2), h))) for v, q in zip(g, Q)]
                check(f'{N}: two layers {r1}/{r2} ohm-m, {1000*e1:.0f}/{1000*e2:.0f} mV/V', max(map(abs, d)) < 2 and math.sqrt(sum(v * v for v in d) / len(d)) < .8, f'worst {max(map(abs, d)):.2f} mV/V, rms {math.sqrt(sum(v*v for v in d)/len(d)):.2f}')
            sub = 2 if N != 48 else 3; x0 = N // 2 - (.5 if sub == 2 else 1 / 3); e1, e2 = .005, .15
            for r1, r2 in ((100, 100), (100, 1000)):
                g = await run(f'x=>x<{x0}?{r1}:{r2}', f'x=>x<{x0}?{e1}:{e2}'); d = [1000 * (v - 1 + app(q, contact(r1, r2, x0)) / app(q, contact(r1 / (1 - e1), r2 / (1 - e2), x0))) for v, q in zip(g, Q) if abs(app(q, contact(r1, r2, x0))) > 5]
                check(f'{N}: vertical contact {r1}/{r2} ohm-m, 5/150 mV/V', max(map(abs, d)) < 3 and math.sqrt(sum(v * v for v in d) / len(d)) < .8, f'worst {max(map(abs, d)):.2f} mV/V, rms {math.sqrt(sum(v*v for v in d)/len(d)):.2f}')
        r = await pg.evaluate("""()=>{const I=(x,z)=>Math.hypot(x-6.2,z-1.5)<.75,R=(x,z)=>I(x,z)?10:100,E=(x,z)=>I(x,z)?.15:.005,Q=arrayQuads('dipole',16).map(q=>[q.a,q.b,q.m,q.n]),g=(r,e,q)=>FWD.charge(r,e,16,q),a=g(R,E,Q),
          c=g(R,E,Q.map(([a,b,m,n])=>[m,n,a,b])),s=g((x,z)=>7*R(x,z),E,Q),z=g(R,()=>0,Q),m=(u,v)=>Math.max(...u.map((x,i)=>Math.abs(x-v[i])));return [m(a,c),m(a,s),Math.max(...z.map(Math.abs))]}""")
        check('current and potential pairs exchanged, and ground 7 times more resistive: same chargeability', r[0] < 1e-8 and r[1] < 1e-8, r[:2]); check('ground without charge gives zero', r[2] < 1e-12, r[2])
        T = await pg.evaluate("""()=>ERT_LIBRARY.IP_DEMO.map(([,,r,e,o])=>Object.keys(o).map(k=>{const Q=arrayQuads(k,16).map(q=>[q.a,q.b,q.m,q.n]),I=(x,z)=>Math.hypot(x-7.5,z-1.5)<.75,R=(x,z)=>I(x,z)?r:100,
          a=FWD.apparent(R,16,Q),c=FWD.charge(R,(x,z)=>I(x,z)?e/1000:.005,16,Q).map(v=>v*1000);return [r,e,k,o[k],[Math.min(...a),Math.max(...a),Math.min(...c),Math.max(...c)]]}))""")
        for t in T:
            for r, e, k, kept, now in t: check(f'book table: body {r} ohm-m {e} mV/V, {k}', all(abs(x - y) <= (.51 if i < 2 else .051) for i, (x, y) in enumerate(zip(kept, now))), [kept, [round(v, 2) for v in now]])
        g = {(t[0][0], t[0][1]): {x[2]: x[4] for x in t} for t in T}
        check('book: sulphides with the resistivity of the ground show in IP only', all(abs(v[1] - 100) < .01 and abs(v[0] - 100) < .01 and v[3] > 15 for v in g[(100, 150)].values()))
        check('book: clay and conductive sulphides have the same resistivity readings', all(g[(10, 150)][k][:2] == g[(10, 30)][k][:2] and g[(10, 150)][k][3] > 2 * g[(10, 30)][k][3] for k in g[(10, 30)]))
        check('book: less than 10 of the 150 mV/V of a resistive body arrives', all(v[3] < 10 for v in g[(5000, 150)].values()))
        a = await pg.evaluate("spM()"); R = dict(await pg.evaluate("ERT_LIBRARY.ipRows()")); w = {'wenner': lambda n: 2 * math.pi * n, 'dipole': lambda n: math.pi * n * (n + 1) * (n + 2), 'schlum': lambda n: math.pi * n * (n + 1)}
        check('book: voltage left = 30 mA x 100 ohm-m x 0.01 / K', all(abs(R[k][i] / (30e-3 * 100 * .01 / (f(n) * a) * 1e6) - 1) < 1e-9 for k, f in w.items() for i, n in enumerate((1, 3, 6))), [[k, [round(v, 1) for v in R[k]]] for k in w])
        for l in ('ar', 'en'):
            t = await pg.evaluate("""async l=>{setLanguage(l);openModal('manual');ERT_LIBRARY.select('arrays');await new Promise(r=>setTimeout(r,300));const b=document.getElementById('libDocBody');
              const o={t:b.innerText,nan:/NaN|undefined|Infinity/.test(b.innerHTML),wide:b.scrollWidth>b.clientWidth+1,p:ERT_LIBRARY.buildPrintableHtml(true)};closeModal(true);return o}""", l)
            w = ('الاستقطاب المستحث: ماذا يضيف للتعدين؟', 'لا يكشف الذهب نفسه', 'لا يقيس IP ولا يحاكيه') if l == 'ar' else ('Induced polarization: what does it add for mining?', 'does not detect gold itself', 'neither measures IP nor simulates it')
            check(f'book ({l}): section and its warnings, also in print', all(x in t['t'] and x in t['p'] for x in w) and not t['nan'] and not t['wide'], [[x in t['t'], x in t['p']] for x in w] + [t['nan'], t['wide']])
        check('no page errors', not err, err); await b.close()
if __name__ == '__main__':
    asyncio.run(main()); print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
