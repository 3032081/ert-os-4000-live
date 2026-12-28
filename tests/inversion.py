"""Inversion (INV in index.html): python3 tests/inversion.py [--shots folder]
1. The matrix J against small changes of the ground. 2. Uniform ground, two layers and a vertical contact whose readings come from the image series, not from our own
   forward model. 3. Two bodies, more noise, bad readings, wrong error. 4. The grounds of the program. 5. The numbers and drawing of the arrays book.
Method, sources and limits: docs/science/inversion.md. Exit code 1 = failed."""
import asyncio, math, pathlib, random, sys
from playwright.async_api import async_playwright
from forward_model import APP, layers, contact, app
SHOTS = sys.argv[sys.argv.index('--shots') + 1] if '--shots' in sys.argv else None; bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, info, flush=True)
    if not ok: bad.append(name)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1366, 'height': 768}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort()); await pg.goto(APP)
        await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000); await pg.evaluate("enterApp('new_gps')")
        quads = lambda k, N=16: pg.evaluate("([k,N])=>arrayQuads(k,N).map(q=>[q.a,q.b,q.m,q.n])", [k, N])
        inv = lambda Q, r, e, N=16: pg.evaluate("([N,quads,rhoa,err])=>{const t=performance.now(),o=INV.run({N,quads,rhoa,err});if(o){o.sens=[...o.sens];o.ms=performance.now()-t}return o}", [N, Q, r, e])
        rng = random.Random(5); noisy = lambda r, e: [v * (1 + e * rng.gauss(0, 1)) for v in r]
        for k in ('dipole', 'pole_dipole', 'pole_pole'):
            r = await pg.evaluate("""k=>{const T=arrayQuads(k,16).map(q=>INV.terms([q.a,q.b,q.m,q.n])),B=INV.blocks(16,4),m=new Float64Array(B.n).map((_,i)=>Math.log(100)+(i%7===3?1.5:i%5===1?-1:0)),R=INV.jacobian(B,m,T);let e=0;
              for(let b=0;b<B.n;b+=9){const f=s=>{const M=m.slice();M[b]+=s;return INV.calc(B,M,T)},p=f(1e-3),q=f(-1e-3);R.J.forEach((r,i)=>e=Math.max(e,Math.abs(Math.log(p[i]/q[i])/2e-3-r[b])))}
              const S=R.J.map(r=>r.reduce((a,v)=>a+v,0));return [e,Math.min(...S),Math.max(...S)]}""", k)
            check(f'{k}: J agrees with small changes of the ground', r[0] < 1e-5, f'{r[0]:.1e}'); check(f'{k}: J of a reading adds up to 1', .999 < r[1] and r[2] < 1.001, r[1:])
        Q = await quads('full_matrix'); o = await inv(Q, [250] * len(Q), .03); check('uniform ground comes back exactly, nothing is added', o['iter'] == 0 and all(abs(v - 250) < .01 for v in o['rho']))
        o = await inv(Q, noisy([250] * len(Q), .03), .03); check('uniform ground with 3% noise stays nearly uniform', max(o['rho']) < 250 * 1.25 and min(o['rho']) > 250 / 1.25, [round(min(o['rho'])), round(max(o['rho']))])
        col = lambda o, i: [o['rho'][j * o['X'] + i] for j in range(o['Z'])]
        def border(o, i, g): # depth where the resistivity passes the value between both layers
            c, z = col(o, i), o['zs']; m = [(z[j] + z[j + 1]) / 2 for j in range(o['Z'])]
            for j in range(o['Z'] - 1):
                a, d = math.log(c[j] / g), math.log(c[j + 1] / g)
                if a * d <= 0: return m[j] + (m[j + 1] - m[j]) * a / (a - d)
            return -1
        for N, k in ((16, 'full_matrix'), (16, 'dipole'), (16, 'schlum'), (16, 'wenner'), (16, 'pole_dipole'), (32, 'full_matrix')):
            Q = await quads(k, N)
            for r1, r2, h in ((100, 1000, 1.5), (100, 10, 1.5), (300, 30, 2)):
                o = await inv(Q, noisy([app(q, layers(r1, r2, h)) for q in Q], .02), .02, N); mid = N // 2 - 1; g = math.sqrt(r1 * r2); d = border(o, mid, g); c = col(o, mid)
                check(f'{N} {k}: two layers {r1}/{r2}, border {h}', .7 * h < d < 1.4 * h and r1 / 1.35 < c[0] < r1 * 1.35 and (c[-1] > r1 * 3 if r2 > r1 else c[-1] < r1 / 3) and .9 < o['chi2'] <= 1.02, f"found {d:.2f}, top {c[0]:.0f}, bottom {c[-1]:.0f}, rms {o['rms']:.1f}%, {o['iter']} passes, {o['ms']:.0f} ms")
        for k in ('full_matrix', 'dipole', 'schlum'):
            Q = await quads(k); o = await inv(Q, noisy([app(q, contact(100, 1000, 7.5)) for q in Q], .02), .02); L = [math.exp(sum(math.log(o['rho'][j * 15 + i]) for j in range(4)) / 4) for i in range(15)]
            check(f'{k}: vertical contact 100/1000 at 7.5', max(L[:6]) < 316 < min(L[9:]), [round(v) for v in L])
        two = "([k,e,s])=>{let u=()=>(s=s*16807%2147483647)/2147483647;const D=ERT_LIBRARY.INV_DEMO,Q=arrayQuads(k,16).map(q=>[q.a,q.b,q.m,q.n]),r=FWD.apparent((x,z)=>{for(const [a,b,c,v] of D.bodies)if(Math.hypot(x-a,z-b)<c)return v;return D.back},16,Q).map(v=>v*(1+e*Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u()))),o=INV.run({N:16,quads:Q,rhoa:r,err:e,zMax:4});return {rho:o.rho,zs:o.zs,rms:o.rms,chi2:o.chi2,r,Q}}"
        rough = lambda o: sum(math.log(o['rho'][i + 1] / o['rho'][i]) ** 2 for i in range(len(o['rho']) - 1) if i % 15 < 14); D = await pg.evaluate("ERT_LIBRARY.INV_DEMO"); keep = None
        for k in D['res']:
            o = await pg.evaluate(two, [k, .03, 11]); was = list(map(int, D['res'][k][3].split())); keep = keep or o
            check(f'book, {k}: the kept numbers are what the calculation gives', max(abs(x / y - 1) for x, y in zip(o['rho'], was)) < .03 and len(was) == len(o['rho']) and [round(min(o['r'])), round(max(o['r']))] == D['res'][k][:2] and abs(o['rms'] - D['res'][k][2]) < .06 and all(abs(x - y) < .001 for x, y in zip(o['zs'], D['zs'])))
            at = lambda f: (lambda i: (i % 15 + .5, (o['zs'][i // 15] + o['zs'][i // 15 + 1]) / 2))(o['rho'].index(f(o['rho'])))
            hi, lo = at(max), at(min); check(f'{k}: both bodies come back within a spacing of their place', math.dist(hi, (4.5, 1.5)) < 1.01 and math.dist(lo, (10.5, 1.5)) < 1.25, [hi, lo, round(max(o['rho'])), round(min(o['rho']))])
        o = await pg.evaluate(two, ['full_matrix', .1, 11]); check('noise of 10%: smoother section, misfit near 10%', rough(o) < rough(keep) and 8 < o['rms'] < 12, [round(rough(o), 1), round(rough(keep), 1), round(o['rms'], 1)])
        Q, r = keep['Q'], keep['r']; x = await inv(Q, [-5 if i in (3, 50) else 0 if i == 70 else v for i, v in enumerate(r)], .03); check('readings of zero or less are left out and counted', x['skipped'] == 3 and x['fit'][3] is None and all(math.isfinite(v) for v in x['rho']))
        x = await inv(Q, r, .001); check('an error given far too small: it stops by itself and says that it does not fit', x['iter'] <= 12 and x['chi2'] > 1 and all(math.isfinite(v) for v in x['rho']), [x['iter'], round(x['chi2'], 1), round(x['rms'], 2)])
        x = await inv(Q, r, [.03] * len(r)); check('an error for every reading works too', .9 < x['chi2'] <= 1.02); check('too few readings: no section', await inv(Q[:3], r[:3], .03) is None)
        check('deep blocks are felt less than shallow ones', sum(x['sens'][:15]) > 3 * sum(x['sens'][-15:]))
        r = await pg.evaluate("""()=>{const o=[];selCount.value='16';for(const c of [...selScen.options].map(x=>x.value))for(const k of ['full_matrix','dipole']){selScen.value=c;selArray.value=k;rebuildSurvey(false);const was=JSON.stringify([S.readings,S.scanIdx]),D=effDepth(),a=spM(),Q=S.readings.map(d=>[d.a,d.b,d.m,d.n]);let s=9;const u=()=>(s=s*16807%2147483647)/2147483647;
          const g=(x,z)=>evalSubsurface(Math.max(0,Math.min(1,x/15)),Math.min(1,z*a/D)),r=FWD.apparent(g,16,Q).map(v=>v*(1+.0226*Math.sqrt(-2*Math.log(u()))*Math.cos(6.2832*u()))),R=INV.run({N:16,quads:Q,rhoa:r,err:.0226}),P=f=>{const v=f(...R.rho),i=R.rho.indexOf(v);return [Math.round(v),(i%15+.5)/15,(R.zs[Math.floor(i/15)]+R.zs[Math.floor(i/15)+1])/2*a/D]};o.push([c,k,P(Math.max),P(Math.min),+R.rms.toFixed(1),was===JSON.stringify([S.readings,S.scanIdx])])}return o}""")
        near = lambda q, x, z: abs(q[1] - x) < .12 and abs(q[2] - z) < .3; WANT = {'gold_void': ((.64, .44), (.34, .36)), 'void': ((.5, .42), None), 'water': (None, (.52, .5))}
        # Independent fixture: aliases must recover the same bodies as their reference ground.
        models = {
            "work:gold": "gold_void",
            "work:void": "void",
            "work:water": "water",
            "work:mine": "gold_void",
            "work:arch": "void",
            "work:utility": "void",
            "work:fracture": "void",
            "work:bedrock": "gold_void",
            "work:subsidence": "void",
            "work:seawater": "water",
            "work:seepage": "water",
            "work:landfill": "water",
            "work:slide": "water",
            "work:quarry": "gold_void",
            "work:clay": "water",
            "work:agri": "water",
            "work:road": "gold_void",
            "work:tank": "void",
            "work:grout": "void",
            "work:thermal": "water",
            "work:earthing": "water",
            "work:corrosion": "water"
        }
        WANT.update({key: WANT[model] for key, model in models.items()})
        for c, k, hi, lo, rms, same in r: w = WANT.get(c); check(f'ground of the program {c}, {k}: its bodies come back in their place', bool(w) and same and (not w[0] or near(hi, *w[0])) and (not w[1] or near(lo, *w[1])), [hi, lo, rms])
        for l in ('ar', 'en'):
            t = await pg.evaluate("""async l=>{setLanguage(l);openModal('manual');ERT_LIBRARY.select('arrays');await new Promise(r=>setTimeout(r,300));const b=document.getElementById('libDocBody'),f=b.querySelector('[data-inv]');if(f)f.scrollIntoView({block:'center'});
              return {t:b.innerText,nan:/NaN|undefined|Infinity/.test(b.innerHTML),wide:b.scrollWidth>b.clientWidth+1,fig:f?f.querySelectorAll('rect').length:0,p:ERT_LIBRARY.buildPrintableHtml(true)}}""", l)
            if SHOTS: await pg.screenshot(path=f'{SHOTS}/inv_{l}.png')
            await pg.evaluate("closeModal(true)"); w = ('من القراءات إلى المقطع: المعالجة العكسية', 'ما زالت مرسومة من الأرض التجريبية') if l == 'ar' else ('From the readings to the section: inversion', 'still drawn from the simulated ground')
            check(f'book ({l}): section, drawing and warning, also in print', all(x in t['t'] and x in t['p'] for x in w) and t['fig'] > 270 and 'data-inv' in t['p'] and not t['nan'] and not t['wide'], [t['fig'], t['nan'], t['wide']])
        check('no page errors', not err, err); await b.close()
if __name__ == '__main__':
    asyncio.run(main()); print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
