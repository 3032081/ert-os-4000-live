"""Choice of the best array by calculation, against known solutions and published comparisons. Run from any folder: python3 tests/best_array.py
1. Share of a cell in a reading: integrated again here with another method. 2. Two layers of nearly equal resistivity (image series): the change of every reading
   when the lower layer changes is the sum of the cells below the boundary. 3. The percentage that comes back: solved again here from the same cells.
4. Limits: more noise never helps, no signal brings nothing back. 5. Order of the arrays in Dahlin and Zhou (2004) and in the cavity study of Applied Sciences 11(7), 3143.
6. The sentences of the book, the section in both languages and in print, and the plan of the assistant.
Sources and limits: docs/science/best-array.md. Uniform ground and small contrast only; no real ground. Exit code 1 = failed."""
import asyncio, math, pathlib, random, sys
from playwright.async_api import async_playwright
APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri(); bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info)
    if not ok: bad.append(name)
def pairs(q): a, b, m, n = q; return [(g, c, p) for g, c, p in ((1, a, m), (-1, b, m), (-1, a, n), (1, b, n)) if c and p]
def cell(q, a, L, x0, x1, z0, z1, n=10, ny=60): # y = sinh(t), trapezoid; midpoints in the cell
    T = pairs(q); G = sum(g / abs(c - p) / a for g, c, p in T); s = 0; h = 9 / ny
    for i in range(n):
        for j in range(n):
            x, z = x0 + (i + .5) * (x1 - x0) / n, z0 + (j + .5) * (z1 - z0) / n
            for g, c, p in T:
                X, Y = x - ((c - 1) * a - L / 2), x - ((p - 1) * a - L / 2)
                for t in range(-ny, ny + 1):
                    y = math.sinh(t * h); s += g * (X*Y + y*y + z*z) / ((X*X + y*y + z*z) * (Y*Y + y*y + z*z)) ** 1.5 * math.cosh(t * h) * h
    return s * (x1 - x0) * (z1 - z0) / n / n / 2 / math.pi / G
def below(q, a, h): # d ln(apparent) / d ln(rho of the lower layer) for a boundary at depth h: image series with a very small contrast
    e = 1e-6; k = ((1 + e) - 1) / ((1 + e) + 1); T = pairs(q); r = lambda c, p: abs(c - p) * a
    G = sum(g / r(c, p) for g, c, p in T); return sum(g * 2 * k / math.hypot(r(c, p), 2 * h) for g, c, p in T) / G / e
def solve(A, b): # Gauss elimination with pivot
    n = len(b); M = [A[i][:] + [b[i]] for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i])); M[i], M[p] = M[p], M[i]
        for r in range(i + 1, n):
            f = M[r][i] / M[i][i]
            if f: M[r] = [u - f * v for u, v in zip(M[r], M[i])]
    x = [0] * n
    for i in reversed(range(n)): x[i] = (M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))) / M[i][i]
    return x
ov = lambda a, b, c, d: max(0, min(b, d) - max(a, c)) / (b - a)
KEYS = ('wenner', 'wenner_beta', 'wenner_gamma', 'schlum', 'dipole', 'gradient', 'pole_dipole', 'pole_pole'); FAR = ('pole_dipole', 'pole_pole')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1366, 'height': 768}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort()); await pg.goto(APP)
        await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000)
        await pg.evaluate("enterApp('new_gps')"); random.seed(4)
        e1, e2 = [], []
        for k in KEYS:
            C = await pg.evaluate("k=>{const c=ERT_LIBRARY.pickCells(k,16);return {...c,rows:c.rows.map(r=>[...r[0]]),Q:arrayQuads(k,16).map(q=>[q.a,q.b,q.m,q.n]),R:arrayQuads(k,16).reach}}", k); X, zs, xs = C['X'], C['zs'], C['xs']
            if abs(C['a'] * C['R'] - 1) > 1e-9: e1.append((k, 'depth'))
            for i in random.sample(range(len(C['rows'])), 3):
                for j, c in ((4, X // 2), (7, X // 2 - 2), (9, X // 2 + 3)):
                    v, w = C['rows'][i][j * X + c], cell(C['Q'][i], C['a'], C['L'], xs[c], xs[c+1], zs[j], zs[j+1])
                    if abs(v - w) > .0015: e1.append((k, C['Q'][i], j, c, v, w))
            for i in range(len(C['rows'])): # boundary at depth 0.7: what is above = the cells above
                up, ex = sum(C['rows'][i][:5 * X]), 1 - below(C['Q'][i], C['a'], .7)
                if abs(up - ex) > .06: e2.append((k, C['Q'][i], round(up, 3), round(ex, 3)))
        check('share of a cell in a reading agrees with another integration', not e1, e1[:4])
        check('two layers: the cells above a boundary add up to the image series, every reading of every array', not e2, (len(e2), e2[:6]))
        # percentage again, for one array and three targets
        C = await pg.evaluate("()=>{const c=ERT_LIBRARY.pickCells('wenner_beta',16);return {...c,rows:c.rows.map(r=>[[...r[0]],r[1]])}}"); X, Z, M, xs, zs = C['X'], C['Z'], C['M'], C['xs'], C['zs']; d = 10
        A = [[0.0] * M for _ in range(M)]
        for r, K in C['rows']:
            y = 1 / (.02 ** 2 + (.1 * K * d / 3000) ** 2)
            for m in range(M):
                v = r[m] * y; Am = A[m]
                for n in range(M): Am[n] += v * r[n]
        A1 = [[v + (i == j) for j, v in enumerate(r)] for i, r in enumerate(A)]; e = []
        for s, w, box in (('block', 5, (-.25, .25, .75, 1.25)), ('vein', 2, (-.1, .1, .5, 1.5)), ('layer', 5, (-99, 99, .75, 1.25))):
            sh = (0,) if s == 'layer' else (-.25, 0, .25); rec = 0
            for c in sh:
                t = [ov(xs[i], xs[i+1], c + box[0], c + box[1]) * ov(zs[j], zs[j+1], box[2], box[3]) for j in range(Z) for i in range(X)]
                y = solve(A1, [sum(u * v for u, v in zip(r, t)) for r in A]); rec += 100 * sum(u * v for u, v in zip(t, y)) / sum(v * v for v in t) / len(sh)
            g = await pg.evaluate("([s,w])=>ERT_LIBRARY.pickOne('wenner_beta',{d:10,w,shape:s}).rec", [s, w])
            if abs(g - rec) > .01: e.append((s, g, rec))
        check('percentage that comes back, solved again', not e, e)
        P = lambda o: pg.evaluate("o=>Object.fromEntries(ERT_LIBRARY.pickArrays(o).map(r=>[r.k,r.rec]))", o); top = lambda r: [k for k in sorted(r, key=lambda k: -r[k]) if k not in FAR]
        R = [await P({'d': 15, 'w': 7.5, 'u': u}) for u in (0, .02, .1, .5, 5, 1e6)]
        check('more noise never helps, and no signal brings nothing back', all(all(x[k] >= y[k] - 1e-9 for x, y in zip(R, R[1:])) and R[-1][k] < .01 and 0 < R[0][k] < 100 for k in KEYS), R)
        r = R[2]; o = sorted(r, key=lambda k: -r[k])
        check('block: Pole-Dipole, Dipole-Dipole, Wenner-Beta first; Pole-Pole and Wenner-Gamma less than half of these (Dahlin and Zhou 2004, waste ponds)', set(o[:3]) == {'pole_dipole', 'dipole', 'wenner_beta'} and max(r['pole_pole'], r['wenner_gamma']) < r[o[2]] / 2, r)
        check('cavity: Dipole-Dipole before Wenner-Schlumberger before Pole-Pole (Applied Sciences 2021)', r['dipole'] > r['schlum'] > r['pole_pole'], o)
        # sentences of the book
        T = await pg.evaluate("ERT_LIBRARY.pickRows().map(([s,d,a,b,c])=>[s,d,a.k,a.rec,b.k,b.rec,c.rec])")
        check('table: Dipole-Dipole for vein and void, Wenner-Schlumberger for a layer', all(x[2] == ('schlum' if x[0] == 'layer' else 'dipole') for x in T) and len(T) == 9, T)
        check('text: Pole-Dipole is ahead of the best two in the table', all(x[6] > x[3] for x in T), T)
        check('text: noise brings Wenner-Beta level with or ahead of Dipole-Dipole', R[3]['wenner_beta'] > R[3]['dipole'] and R[1]['dipole'] > R[1]['wenner_beta'] + 3, R[3])
        n = top(await P({'d': 60, 'w': 30, 'shape': 'layer', 'u': .5})); check('text: layer with much noise and depth: Wenner-Alpha', n[0] == 'wenner', n)
        n = [top(await P({'d': 30, 'w': w, 'shape': s, 'N': 32}))[0] for s, w in (('vein', 6), ('block', 15))]; check('text: 32 electrodes and a deep target: Wenner-Beta', n == ['wenner_beta'] * 2, n)
        n = await pg.evaluate("['dipole','schlum','gradient'].map(k=>{const o=ERT_LIBRARY.pickOne(k,{d:15,w:7.5});return [o.an,o.rec]})"); check('text: nearly the same change of a reading, very different percentage', abs(n[1][0] / n[2][0] - 1) < .05 and abs(n[0][0] / n[1][0] - 1) < .3 and n[0][1] > 1.8 * n[1][1], n)
        for l in ('ar', 'en'):
            t = await pg.evaluate("""async l=>{setLanguage(l);openModal('manual');ERT_LIBRARY.select('arrays');await new Promise(r=>setTimeout(r,300));const b=document.getElementById('libDocBody');
              const o={t:b.innerText,nan:/NaN|undefined|Infinity/.test(b.innerHTML),wide:b.scrollWidth>b.clientWidth+1,p:ERT_LIBRARY.buildPrintableHtml(true)};closeModal(true);return o}""", l)
            w = ('أي مصفوفة لهذا الهدف؟', 'وليست وعدًا', 'رقم مفترض') if l == 'ar' else ('Which array for this target?', 'not a promise', 'assumed figure')
            check(f'book ({l}): section and limits, also in print', all(x in t['t'] and x in t['p'] for x in w) and not t['nan'] and not t['wide'], [x in t['t'] for x in w])
        # the assistant takes the calculated array
        L = await pg.evaluate("""()=>{const o=[];for(const t of ['gold','void','arch','water','ore','fracture'])for(const s of ['dry','rock','wet','tight'])for(const [d,w,c] of [[8,3,16],[30,6,32],[100,.5,16],[2,80,128]]){const t0=performance.now(),r=ERT_AI_VOICE.computePlan({target:t,depth:d,width:w,soil:s,count:c});
          o.push([t,s,d,r.plan.arr,r.plan.alt,/نتيجة الحساب/.test(r.html)&&!/NaN|undefined|Infinity/.test(r.html),performance.now()-t0])}return o}""")
        check('assistant: a calculated array and a different second choice, with the reason', all(x[5] and x[3] in KEYS and x[4] in KEYS and x[3] != x[4] for x in L), [x for x in L if not x[5] or x[3] == x[4]])
        check('assistant: remote electrodes only for a tight site', all((x[3] in FAR) == (x[1] == 'tight') for x in L), L)
        check('assistant: a plan takes less than 5 s', max(x[6] for x in L) < 5000, max(x[6] for x in L))
        n = await pg.evaluate("()=>{const r=ERT_AI_VOICE.computePlan({target:'whatever',depth:10,width:3,soil:'dry',count:16});return [r.plan.arr,r.plan.alt]}"); check('assistant: a general survey keeps Full Matrix', n == ['full_matrix', 'schlum'], n)
        # The advised number of electrodes, or the advised array, must really be enough for depth and width together
        W = await pg.evaluate("""()=>{const o=[],enough=(k,n,d,w)=>Math.max(.5,Math.ceil(d/arrayQuads(k,n).reach*4)/4)<=Math.max(.5,+(w/1.5).toFixed(2)),key={'Pole-Dipole':'pole_dipole','Pole-Pole':'pole_pole'};
          for(const [t,s,d,w,c] of [['void','tight',250,.5,16],['gold','dry',15,3,32],['gold','dry',30,3,32],['void','tight',30,3,16],['gold','dry',60,4,64],['ore','rock',100,5,48],['ore','rock',100,5,128],['gold','dry',5,8,32]]){
            const r=ERT_AI_VOICE.computePlan({target:t,soil:s,depth:d,width:w,count:c}),n=(r.html.match(/بزيادة الأقطاب إلى <b>(\\d+)/)||[])[1],far=(r.html.match(/<b>((?:Pole-(?:Dipole|Pole)(?: \\/ )?)+)<\\/b>\\./)||[])[1],no=/لا يكفي أي عدد/.test(r.html),warn=/تنبيه دقة/.test(r.html);
            o.push([d,w,c,r.plan.arr,n||'',far||'',no,warn===!enough(r.plan.arr,c,d,w)&&(!n||(+n>c&&enough(r.plan.arr,+n,d,w)))&&no===(warn&&![16,24,32,48,64,96,128].some(m=>m>c&&enough(r.plan.arr,m,d,w)))&&(far||'').split(' / ').filter(Boolean).every(k=>enough(key[k],c,d,w))])}return o}""")
        check('assistant: the number of electrodes it advises is enough, or it says that none is', all(x[7] for x in W) and any(x[6] and not x[5] for x in W) and any(x[6] and x[5] for x in W) and any(x[4] for x in W), W)
        check('no page errors', not err, err); await b.close()
asyncio.run(main())
print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
