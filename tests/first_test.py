"""First field test (chapter 6 of the field manual) against calculation. Run from any folder: python3 tests/first_test.py
1. Table of known objects: calculated again; the long void also without our model (small bodies in the field of a point source); the compact ones as spheres, and the sphere
against the sensitivity of a point array (small contrast). 2. Stake depth against a sum over point sources. 3. Resistances of the bench stage. 4. Book in Arabic and English:
safety words, also in print; no wide tables. Study, sources and limits: docs/science/first-test.md. Not tested: real ground, a real instrument. Exit code 1 = failed."""
import asyncio, math, random, sys
from playwright.async_api import async_playwright
from forward_model import APP
bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, info, flush=True)
    if not ok: bad.append(name)
PAIRS = lambda q: ((1, q[0], q[2]), (-1, q[1], q[2]), (-1, q[0], q[3]), (1, q[1], q[3]))
def ball(q, D, top, f, c=7.5): # change in %, sphere of diameter D; f = (rho2 - rho1) / (2 rho2 + rho1): 0.5 void, -1 metal. Surface: twice the field of free space
    h = top + D / 2; u = g = 0
    for s, C, P in PAIRS(q): x, X = C - 1 - c, P - 1 - c; g += s / abs(C - P); u += s * 2 * f * (D / 2) ** 3 * (x * X + h * h) / (math.hypot(x, h) * math.hypot(X, h)) ** 3
    return 100 * u / g
def longvoid(q, h, area, c=7.5, n=300, Y=40): # change in %, thin empty tunnel across the line: dipoles along it, 2 across the axis and 1 along it
    u = g = 0; L = math.asinh(Y)
    for s, C, P in PAIRS(q):
        x, X = C - 1 - c, P - 1 - c; g += s / abs(C - P); t = 0
        for i in range(n): v = (i + .5) / n * L; y = math.sinh(v); t += 2 * math.cosh(v) * L / n * (2 * (x * X + h * h) + y * y) / (4 * math.pi) / ((x * x + h * h + y * y) * (X * X + h * h + y * y)) ** 1.5
        u += s * 2 * area * t
    return 100 * u / g
def stake(q, L, a, n=40): # stakes as rows of point sources with their images; n differs from the book on purpose
    z = [(i + .5) * L / n for i in range(n)]; u = g = 0
    for s, C, P in PAIRS(q): r = abs(C - P) * a; g += s / r; u += s * sum(1 / math.hypot(r, p - o) + 1 / math.hypot(r, p + o) for p in z for o in z) / (2 * n * n)
    return 100 * (u / g - 1)
big = lambda v: max(abs(x) for x in v)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1280, 'height': 720}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort()); await pg.goto(APP)
        await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000); await pg.evaluate("enterApp('new_gps')")
        F = await pg.evaluate("ERT_LIBRARY.FIRST"); Q = await pg.evaluate("['dipole','wenner','full_matrix'].map(k=>arrayQuads(k,16).map(q=>[q.a,q.b,q.m,q.n]))")
        run = "([k,t,r])=>{const Q=arrayQuads(k,16).map(q=>[q.a,q.b,q.m,q.n]),v=FWD.apparent((x,z)=>Math.abs(x-7.5)<.5&&z>t&&z<t+1?r:100,16,Q,8);return Math.max(...v.map(x=>Math.abs(x-100)))}"
        for t, dv, wv, cv, dm, cm in F:
            n = [await pg.evaluate(run, [k, t, r]) for k, r in (('dipole', 1e8), ('wenner', 1e8), ('dipole', .001))]
            check(f'book table, top at {t}: long objects', all(abs(x - y) <= max(.6, .02 * y) for x, y in zip(n, (dv, wv, dm))), [round(x, 1) for x in n])
            c = [big(ball(q, 1, t, f) for q in Q[0]) for f in (.5, -1)]; check(f'  compact objects (sphere)', all(abs(x - y) <= .51 if y >= 5 else abs(x - y) <= .06 for x, y in zip(c, (cv, cm))), [round(x, 2) for x in c])
            if t >= 1: x = big(longvoid(q, t + .5, 1) for q in Q[0]); check('  long void without our model', abs(x / n[0] - 1) < .05, round(x, 1))
        q = (2, 1, 5, 6); h = 1.7; c = 3; rnd = random.Random(3); N = 60000; eps = .01; o = [] # small contrast: the sphere must equal the integral of grad.grad over its volume
        for R in (.2, .5): # the formula takes the field as uniform inside the sphere: exact for a small one, a few % out for a large one
            s = g = 0
            for S, C, P in PAIRS(q): g += S / abs(C - P)
            for _ in range(N):
                while True:
                    x, y, z = (rnd.uniform(-R, R) for _ in 'xyz')
                    if x * x + y * y + z * z < R * R: break
                for S, C, P in PAIRS(q): u, v, w = c + x - C + 1, c + x - P + 1, h + z; s += S * (u * v + y * y + w * w) / ((u * u + y * y + w * w) * (v * v + y * y + w * w)) ** 1.5
            o.append(ball(q, 2 * R, h - R, eps / (3 + 2 * eps), c) / (100 * eps * s / N * (4 / 3 * math.pi * R ** 3) / (2 * math.pi) / g) - 1)
        check('sphere of 1% contrast = sum of the sensitivity over its volume (small sphere 1.5%, one spacing wide 6%)', abs(o[0]) < .015 and abs(o[1]) < .06, [round(100 * x, 1) for x in o])
        d = big(ball(q, .77, 1, -1) for q in Q[0]); check('one drum with its top at 1 m, spacing 1 m: about 4% in the book', 3.5 < d < 4.5, round(d, 2))
        E = await pg.evaluate("['dipole','wenner'].map(k=>[.1,.2,.3].map(L=>[1,2,5].map(a=>ERT_LIBRARY.stakeErr(k,L,a))))"); w = [[[stake(q, L, a) for a in (1, 2, 5)] for L in (.1, .2, .3)] for q in ((2, 1, 3, 4), (1, 4, 2, 3))]
        check('stake depth table against a sum of point sources, always lower', all(abs(x - y) < .02 and x < 0 for A, B in zip(E, w) for r, o in zip(A, B) for x, y in zip(r, o)), [round(E[0][2][0], 2), round(E[1][2][0], 2)])
        check('a stake of 5% of the spacing (ASTM G57) changes the reading by less than 0.3%', abs(await pg.evaluate("ERT_LIBRARY.stakeErr('dipole',.05,1)")) < .3)
        r = sorted(100 / (2 * math.pi) * abs(sum(s / abs(C - P) for s, C, P in PAIRS(q))) / 2 for q in Q[2]); check('bench: 0.012 to 8 ohm for 100 ohm-m, 2 m, Full Matrix', round(r[0], 3) == .012 and round(r[-1]) == 8, [round(r[0], 4), round(r[-1], 2)])
        for l in ('ar', 'en'):
            for W, H in ((1280, 720), (1366, 768), (1920, 1080)):
                await pg.set_viewport_size({'width': W, 'height': H})
                t = await pg.evaluate("""async l=>{setLanguage(l);openModal('manual');ERT_LIBRARY.select('field');await new Promise(r=>setTimeout(r,300));const b=document.getElementById('libDocBody');
                  const o={t:b.innerText,nan:/NaN|undefined|Infinity/.test(b.innerHTML),wide:b.scrollWidth>b.clientWidth+1,p:ERT_LIBRARY.buildPrintableHtml(true)};closeModal(true);return o}""", l)
                w = ('قبل موافقة مكتوبة من مهندس سلامة كهربائية', 'هذا البرنامج لا يشغّل أي خرج', 'القفل لا يُفك قبل معرفة السبب', 'لا تُعد القراءة لأنها لا توافق التوقع', 'لم يُجرّب شيء من هذا') if l == 'ar' else ('has approved the instrument and this plan in writing', 'this program switches no output on', 'The lock is not cleared before the cause is known', 'Do not repeat a reading because it does not agree', 'None of this was tried on real ground')
                check(f'book ({l}, {W}): safety words, also in print', all(x in t['t'] and x in t['p'] for x in w) and not t['nan'] and not t['wide'] and '|' not in t['t'] and '-0.0%' not in t['t'], [x for x in w if x not in t['t'] or x not in t['p']] + [t['nan'], t['wide']])
        check('no page errors', not err, err); await b.close()
if __name__ == '__main__':
    asyncio.run(main()); print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
