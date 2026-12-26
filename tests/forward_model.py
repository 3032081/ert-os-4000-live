"""Forward model (FWD in index.html) against known solutions. Run from any folder: python3 tests/forward_model.py
1. Two layers (image series) and a vertical contact (one image), every reading of eight arrays. 2. Uniform ground, reciprocity, scale. 3. Bessel functions and the
   inverse transform. 4. A mesh twice as fine changes little. 5. Limits for the grounds of the program, and the section of the arrays book.
Method, sources and limits: docs/science/forward-model.md. Straight line, flat surface, ground that does not change across the line. Exit code 1 = failed."""
import asyncio, math, pathlib, sys
from playwright.async_api import async_playwright
APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri(); bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, info, flush=True)
    if not ok: bad.append(name)
KEYS = ('wenner', 'wenner_beta', 'wenner_gamma', 'schlum', 'dipole', 'gradient', 'pole_dipole', 'pole_pole')
def layers(r1, r2, h): # potential x 2 pi for 1 A
    k = (r2 - r1) / (r2 + r1)
    def v(c, p):
        r, s = abs(c - p), 1 / abs(c - p)
        for m in range(1, 3000):
            t = 2 * k ** m / math.hypot(r, 2 * m * h); s += t
            if abs(t) < 1e-12: break
        return r1 * s
    return v
def contact(r1, r2, x0): # r1 before x0, r2 after it
    k = (r2 - r1) / (r2 + r1)
    def v(c, p):
        a, b = c - 1 - x0, p - 1 - x0; r = abs(a - b); q, s = (r1, k) if a < 0 else (r2, -k)
        return q * (1 / r + s / abs(a + b)) if a * b > 0 else q * (1 + s) / r
    return v
def app(q, v):
    T = [(g, c, p) for g, c, p in ((1, q[0], q[2]), (-1, q[1], q[2]), (-1, q[0], q[3]), (1, q[1], q[3])) if c and p]
    return sum(g * v(c, p) for g, c, p in T) / sum(g / abs(c - p) for g, c, p in T)
def k0(x, n=1): # integral of exp(-x cosh t) cosh(n t)
    h = .01; return h * sum((.5 if i == 0 else 1) * math.exp(-x * math.cosh(i * h)) * math.cosh(n * i * h) for i in range(1200) if x * math.cosh(i * h) < 700)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1366, 'height': 768}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort()); await pg.goto(APP)
        await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000); await pg.evaluate("enterApp('new_gps')")
        e = [x for x in (.01, .3, 1, 1.99, 2.01, 7, 40) for g in [await pg.evaluate("x=>FWD.K01(x)", x)] if abs(g[0] / k0(x, 0) - 1) > 1e-6 or abs(g[1] / k0(x) - 1) > 1e-6]; check('Bessel K0 and K1 agree with their integrals', not e, e)
        e = await pg.evaluate("[32,60,124,508].map(R=>{let e=0;for(let r=.5;r<=R;r*=1.02)e=Math.max(e,Math.abs(FWD.waves(R).reduce((s,[k,w])=>s+w*FWD.K01(k*r)[0],0)*r-1));return e})"); check('inverse transform gives 1/r within 0.1%', max(e) < .001, [f'{x:.1e}' for x in e])
        for N in (16, 48, 128):
            Q = await pg.evaluate("([K,N])=>K.map(k=>{const q=arrayQuads(k,N),s=Math.max(1,Math.floor(q.length/250));return q.filter((_,i)=>i%s===0).map(q=>[q.a,q.b,q.m,q.n])})", [KEYS, N])
            F, near = [q for l in Q for q in l], lambda h: pg.evaluate("([N,h])=>FWD.mesh(N,N>64?2:N>32?3:4).z.reduce((a,b)=>Math.abs(b-h)<Math.abs(a-h)?b:a)", [N, h])
            run = lambda js: pg.evaluate("([N,Q,f])=>{const r=eval(f),t=performance.now();return [FWD.apparent(r,N,Q),performance.now()-t]}", [N, F, js])
            u, _ = await run('()=>250'); check(f'{N}: uniform ground gives its own resistivity', max(abs(x / 250 - 1) for x in u) < 1e-6)
            for r1, r2, h, lim, lr in ((100, 1000, 2, .06, .015), (100, 10, 2, .06, .02), (300, 14, 5, .06, .015), (50, 5000, 2, .13, .05)):
                h = await near(h); g, ms = await run(f'(x,z)=>z<{h}?{r1}:{r2}'); w = [app(q, layers(r1, r2, h)) for q in F]; d = [x / y - 1 for x, y in zip(g, w)]; i = max(range(len(d)), key=lambda i: abs(d[i])); rms = math.sqrt(sum(x * x for x in d) / len(d))
                check(f'{N}: two layers {r1}/{r2} at {h:.2f}', abs(d[i]) < lim and rms < lr, f'rms {100*rms:.2f}%, worst {100*d[i]:.1f}% at {F[i]}, {ms:.0f} ms')
            sub = 2 if N != 48 else 3; x0 = N // 2 - (.5 if sub == 2 else 1 / 3); r1, r2 = 100, 1000
            for r1, r2 in ((100, 1000), (100, 10)):
                g, _ = await run(f'x=>x<{x0}?{r1}:{r2}'); d = [x / app(q, contact(r1, r2, x0)) - 1 for q, x in zip(F, g) if abs(app(q, contact(r1, r2, x0))) > 5]; check(f'{N}: vertical contact {r1}/{r2}', max(map(abs, d)) < .05 and math.sqrt(sum(x * x for x in d) / len(d)) < .01, f'rms {100*math.sqrt(sum(x*x for x in d)/len(d)):.2f}%, worst {100*max(map(abs,d)):.1f}%')
        r = await pg.evaluate("""()=>{const G=R=>(x,z)=>Math.hypot(x-6.2,z-1.5)<.75?R:100,V=FWD.potentials(G(5000),16);let e=0;for(let c=1;c<=16;c++)for(let p=1;p<c;p++)e=Math.max(e,Math.abs(V(c,p)/V(p,c)-1));
          const Q=arrayQuads('full_matrix',16).map(q=>[q.a,q.b,q.m,q.n]),A=FWD.apparent(G(5000),16,Q),B=FWD.apparent((x,z)=>7*G(5000)(x,z),16,Q),C=FWD.apparent(G(5000),16,Q,8);return [e,Math.max(...A.map((a,i)=>Math.abs(B[i]/a/7-1))),Math.sqrt(A.reduce((s,a,i)=>s+(C[i]/a-1)**2,0)/A.length)]}""")
        check('current and potential electrode exchanged: same reading', r[0] < 1e-8, r[0]); check('ground 7 times more resistive: readings 7 times', r[1] < 1e-8, r[1]); check('mesh twice as fine changes the readings over a body by less than 1.5% rms', r[2] < .015, f'{100*r[2]:.2f}%')
        r = await pg.evaluate("""()=>{const o=[];selCount.value='16';for(const c of [...selScen.options].map(x=>x.value))for(const k of ['full_matrix','pole_dipole','pole_pole']){selScen.value=c;selArray.value=k;rebuildSurvey(false);const D=effDepth(),a=spM(),g=(x,z)=>evalSubsurface(Math.max(0,Math.min(1,x/15)),Math.min(1,z*a/D));let lo=1e9,hi=0;for(let i=0;i<=60;i++)for(let j=0;j<=60;j++){const v=g(i/4,j/60*D/a);lo=Math.min(lo,v);hi=Math.max(hi,v)}
          const v=FWD.apparent(g,16,S.readings.map(d=>[d.a,d.b,d.m,d.n]));o.push([c,k,lo,hi,Math.min(...v),Math.max(...v)])}return o}""")
        check('the grounds of the program: readings stay inside the range of the ground', all(x[2] < x[4] < x[5] < x[3] for x in r), [[x[0], x[1]] + [round(v) for v in x[2:]] for x in r])
        T = await pg.evaluate("ERT_LIBRARY.fwdRows()"); check('book: a resistive body lifts and a conductive one lowers the readings, both far from the body itself', len(T) == 8 and all(100 < x[1] < 1000 and 20 < x[2] < 100 for x in T), [[x[0], round(x[1]), round(x[2])] for x in T])
        for l in ('ar', 'en'):
            t = await pg.evaluate("""async l=>{setLanguage(l);openModal('manual');ERT_LIBRARY.select('arrays');await new Promise(r=>setTimeout(r,300));const b=document.getElementById('libDocBody');
              const o={t:b.innerText,nan:/NaN|undefined|Infinity/.test(b.innerHTML),wide:b.scrollWidth>b.clientWidth+1,p:ERT_LIBRARY.buildPrintableHtml(true)};closeModal(true);return o}""", l)
            w = ('كم يظهر من الجسم في القراءة نفسها؟', 'ما زالت تقريبًا أبسط') if l == 'ar' else ('How much of a body do the readings themselves show?', 'still a simpler approximation')
            check(f'book ({l}): section and its warning, also in print', all(x in t['t'] and x in t['p'] for x in w) and not t['nan'] and not t['wide'])
        check('no page errors', not err, err); await b.close()
if __name__ == '__main__': # tests/inversion.py uses the known solutions above
    asyncio.run(main()); print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
