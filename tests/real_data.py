"""The program against real published field readings: python3 tests/real_data.py [--shots folder]
Three Schlumberger soundings of the U.S. Geological Survey (tests/data/usgs-ofr-2004-1053.json) and the layers that their own program found.
1. The copied numbers: their layers, calculated by a layered solution that does not use our model, give their readings. 2. Our inversion (INV) on the real
readings against their layers, and against the simplest answer: one value for the whole ground. 3. The viewer of real readings. 4. The numbers of the arrays book.
A sounding looks at one place only: the same readings are repeated along the line, so flat layers are assumed. docs/science/real-data.md. Exit code 1 = failed."""
import asyncio, json, math, pathlib, sys
from playwright.async_api import async_playwright
from forward_model import APP, app, layers
SHOTS = sys.argv[sys.argv.index('--shots') + 1] if '--shots' in sys.argv else None; bad = []; FT = .3048
DATA = json.loads((pathlib.Path(__file__).parent / 'data' / 'usgs-ofr-2004-1053.json').read_text())['soundings']
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, info, flush=True)
    if not ok: bad.append(name)
def j1(x): # Bessel J1, polynomials of Abramowitz and Stegun 9.4.4 and 9.4.6
    poly = lambda t, *c: sum(v * t ** i for i, v in enumerate(c))
    if x < 3: return x * poly((x / 3) ** 2, .5, -.56249985, .21093573, -.03954289, .00443319, -.00031761, .00001109)
    t = 3 / x; return poly(t, .79788456, .00000156, .01659667, .00017105, -.00249511, .00113653, -.00020033) * math.cos(x + poly(t, -2.35619449, .12499612, .0000565, -.00637879, .00074348, .00079824, -.00029166)) / math.sqrt(x)
GL = [(s * x, w) for x, w in ((.2386191861, .4679139346), (.6612093865, .3607615730), (.9324695142, .1713244924)) for s in (-1, 1)]
def schlum(L): # L = [depth of the bottom, resistivity], the last without a bottom. Apparent resistivity for a very short M-N at the distance r from A and from B
    H = [b[0] - a for a, b in zip([0] + [x[0] for x in L], L[:-1])]; R = [r for _, r in L]
    def T(l):
        t = R[-1]
        for h, r in zip(H[::-1], R[:-1][::-1]): q = math.tanh(l * h); t = (t + r * q) / (1 + t * q / r)
        return t
    def at(r): # rho1 + r^2 x integral of (T - rho1) J1(l r) l dl, one half wave after another; the sums are averaged again and again so that they settle
        s, S = 0, []
        for k in range(60):
            a, b = k * math.pi / r, (k + 1) * math.pi / r; s += (b - a) / 2 * sum(w * (T(l) - R[0]) * j1(l * r) * l for x, w in GL for l in [(a + b) / 2 + x * (b - a) / 2]); S.append(s)
        S = S[-25:]
        while len(S) > 1: S = [(x + y) / 2 for x, y in zip(S, S[1:])]
        return R[0] + r * r * S[0]
    return at
def longer(at, d, m): # the same with M-N of a real length: half of it is m x d
    g = [(m * d * x, w / 2) for x, w in GL]; return sum(w * at(d + x) / (d + x) ** 2 for x, w in g) / sum(w / (d + x) ** 2 for x, w in g)
def segments(s): # a new distance M-N starts where the spacing goes back
    S = [[]]
    for d, r in zip(s['ab2_ft'], s['rhoa']):
        if S[-1] and d <= S[-1][-1][0]: S.append([])
        S[-1].append((d, r))
    return S
def joined(s): # every segment moved onto the next one, as the report does: factors, spacings written twice, and one curve
    S = segments(s); F = [1] * len(S); two = []
    for i in range(len(S) - 2, -1, -1):
        a, b = dict(S[i]), dict(S[i + 1]); q = [math.log(b[k] / a[k]) for k in a if k in b]; two += q; F[i] = F[i + 1] * math.exp(sum(q) / len(q))
    P = {}
    for f, g in zip(F, S):
        for d, r in g: P.setdefault(d * FT, []).append(math.log(r * f))
    return F, two, sorted((d, math.exp(sum(v) / len(v))) for d, v in P.items())
def between(C, d): # straight line between two neighbours, both scales logarithmic
    for (a, u), (b, v) in zip(C, C[1:]):
        if a <= d <= b: t = math.log(d / a) / math.log(b / a); return math.exp(math.log(u) * (1 - t) + math.log(v) * t)
rms = lambda v: math.sqrt(sum(x * x for x in v) / len(v))
mid = lambda v: sorted(v)[len(v) // 2]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1366, 'height': 768}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort()); await pg.goto(APP)
        await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); await pg.evaluate("enterApp('new_gps');HELP.set({on:false})")
        # 1. the layered solution, then the copied numbers
        e = [schlum([[2, a], [0, c]])(r) / app((1, 1 + 2 * r, 1 + r - .01, 1 + r + .01), layers(a, c, 2)) - 1 for a, c in ((100, 1000), (100, 5)) for r in (1.5, 4, 20, 150)]; check('layered solution = image series of two layers', max(map(abs, e)) < .003, f'{max(map(abs, e)):.1e}')
        e = [schlum([[1, 80], [4, 80], [9, 9], [0, 9]])(r) / schlum([[4, 80], [0, 9]])(r) - 1 for r in (1, 10, 90)]; check('two equal layers are one layer', max(map(abs, e)) < 1e-6)
        out, allTwo = [], []
        for s in DATA:
            F, two, C = joined(s); allTwo += [abs(x) for x in two]; at = schlum(s['layers']); n = s['id']; raw = [at(d * FT) / r - 1 for d, r in zip(s['ab2_ft'], s['rhoa'])]; mov = [at(d) / r - 1 for d, r in C]
            check(f'sounding {n}: whole, positive, layers go down', len(s['ab2_ft']) == len(s['rhoa']) and min(s['rhoa']) > 0 and all(x[0] < y[0] for x, y in zip(s['layers'], s['layers'][1:-1])), [len(s['rhoa']), len(segments(s))])
            check(f'sounding {n}: the layers of the report give its readings, better after the segments are joined', rms(mov) < .16 and rms(mov) < .85 * rms(raw), [f'{100 * rms(raw):.0f}% as measured', f'{100 * rms(mov):.0f}% joined', [round(x, 2) for x in F]])
            m = [abs(longer(at, d, .2) / at(d) - 1) for d, _ in C]; check(f'sounding {n}: a real length of M-N changes the reading by less than 15%', max(m) < .15, f'{100 * max(m):.0f}%')
            out.append([n, len(s['rhoa']), min(s['rhoa']), max(s['rhoa']), round(100 * (math.exp(max(map(abs, two))) - 1))])
        check('the same spacing with another M-N: half of the pairs differ by about 10%', len(allTwo) == 13 and .08 < mid(allTwo) < .12, [f'{100 * mid(allTwo):.0f}%', len(allTwo)])
        # 2. our inversion: 48 electrodes every 3 m; short M-N only (n from 2), error 10% from the pairs above
        N, a = 48, 3; Q = [[c - n, c + 1 + n, c, c + 1] for n in range(2, N // 2) for c in range(n + 1, N - n)]; z0, z1 = .19 * 5 * a, .19 * (N - 1) * a; Z = [z0 * (z1 / z0) ** (i / 59) for i in range(60)]; look = lambda L, z: math.log(next(r for d, r in L if d > z or d == 0)); own = []
        for s, row in zip(DATA, out):
            C = joined(s)[2]; r = [between(C, (q[2] - q[0] + .5) * a) for q in Q]
            o = await pg.evaluate("([N,quads,rhoa,err])=>{const o=INV.run({N,quads,rhoa,err});return {c:Array.from({length:o.Z},(_,j)=>o.rho[j*o.X+(o.X>>1)]),zs:o.zs,rms:o.rms,chi:o.chi2,bodies:INV.bodies(o).length}}", [N, Q, r, .1])
            L = [[o['zs'][j + 1] * a if j < len(o['c']) - 1 else 0, v] for j, v in enumerate(o['c'])]; own.append(L); f = lambda g, t: math.exp(rms([g(z) - look(t['layers'], z) for z in Z])); one = math.log(mid(r)); us, flat = f(lambda z: look(L, z), s), f(lambda z: one, s); x, y = [look(L, z) for z in Z], [look(s['layers'], z) for z in Z]; mx, my = sum(x) / 60, sum(y) / 60
            cor = sum((p - mx) * (q - my) for p, q in zip(x, y)) / math.sqrt(sum((p - mx) ** 2 for p in x) * sum((q - my) ** 2 for q in y))
            check(f"sounding {s['id']}: our section fits the real readings within 10% and invents no body", o['chi'] <= 1.02 and o['bodies'] == 0, [f"RMS {o['rms']:.1f}%", f"chi2 {o['chi']:.2f}"])
            check(f"sounding {s['id']}: closer to the layers of the report than one value, {z0:.0f} to {z1:.0f} m", us < 1.5 and us < .85 * flat and cor > .8, [f'{us:.2f} times', f'one value {flat:.2f} times', f'correlation {cor:.2f}', [f(lambda z: look(L, z), t).__round__(2) for t in DATA]])
            g = schlum(L); e = [g(d) / v - 1 for d, v in C if 2.5 * a <= d <= (N / 2 - .5) * a]; check(f"sounding {s['id']}: our layers, by the independent solution, give the real readings", rms(e) < .25, [f'{100 * rms(e):.0f}%', len(e)])
            row += [round(o['rms'], 1), round(us, 2), round(flat, 2)]
        # 3. the viewer
        text = 'Line,A,B,M,N,rho\n' + ''.join(f"S{s['id']},{-d * FT:.4f},{d * FT:.4f},{-d * FT / 5:.4f},{d * FT / 5:.4f},{r}\n" for s in DATA for d, r in zip(s['ab2_ft'], s['rhoa']))
        for l in ('ar', 'en'):
            await pg.evaluate("l=>{setLanguage(l);openModal('csv_read')}", l); await pg.select_option('#csvMode', 'm')
            await pg.evaluate("()=>{const c=CanvasRenderingContext2D.prototype,f=c._f||(c._f=c.fillText);window.said=[];c.fillText=function(t,x,y){if(this.canvas.id==='csvCv')said.push([t,Math.round(x),Math.round(y)]);return f.apply(this,arguments)}}")
            await pg.set_input_files('input[onchange="csvLoad(this)"]', {'name': 'usgs.csv', 'mimeType': 'text/csv', 'buffer': text.encode()}); await pg.wait_for_timeout(500)
            r = await pg.evaluate("()=>{const t=document.querySelector('#csvCv').parentElement.querySelector('tbody td');return {rho:_csv.rows.map(r=>r.rho),bad:_csv.bad,sim:_csv.sim,z:_csv.rows.filter(r=>r.line==='S1').map(r=>r.z),said,dir:getComputedStyle(t).direction,t:t.textContent}}")
            check(f'viewer ({l}): every real reading comes in unchanged', r['rho'] == [v for s in DATA for v in s['rhoa']] and r['bad'] == 0 and not r['sim'] and r['z'] == sorted(r['z']))
            check(f'viewer ({l}): a negative place keeps its sign on the left', r['t'] == '-0.9144' and r['dir'] == 'ltr', [r['t'], r['dir']])
            top = [q for q in r['said'] if q[2] == 14]; check(f'viewer ({l}): readings at one place have one number on the axis', len({tuple(q) for q in top}) == 1 and len(top) * 6 == len(r['said']), top)
            if SHOTS: await pg.screenshot(path=f'{SHOTS}/real_csv_{l}.png')
        # 4. the book
        kept = await pg.evaluate("ERT_LIBRARY.REAL_USGS"); near = lambda x, y: len(x) == len(y) and all(abs(u - v) <= (.021 if i > 5 else .11 if i == 5 else 1e-9) for i, (u, v) in enumerate(zip(x, y))); check('book: the kept numbers are what the calculation gives', len(kept) == 3 and all(near(x, y) for x, y in zip(kept, out)), out)
        for l, w in (('ar', ('البرنامج أمام قراءات حقيقية منشورة', 'مياه البحر')), ('en', ('The program against real published readings', 'sea water'))):
            t = await pg.evaluate("""async l=>{setLanguage(l);openModal('manual');ERT_LIBRARY.select('arrays');await new Promise(r=>setTimeout(r,300));const b=document.getElementById('libDocBody'),h=[...b.querySelectorAll('h3,h4,.lib-sub')].find(x=>/قراءات حقيقية منشورة|real published readings/.test(x.textContent));if(h)h.scrollIntoView();
              return {t:b.innerText,nan:/NaN|undefined|Infinity/.test(b.innerHTML),wide:b.scrollWidth>b.clientWidth+1,h:!!h,p:ERT_LIBRARY.buildPrintableHtml(true)}}""", l)
            if SHOTS: await pg.screenshot(path=f'{SHOTS}/real_book_{l}.png')
            check(f'book ({l}): section shown and printed, nothing cut', all(x in t['t'] and x in t['p'] for x in w) and t['h'] and not t['nan'] and not t['wide'], [t['h'], t['nan'], t['wide']]); await pg.evaluate("closeModal(true)")
        check('no page errors', not err, err); await b.close()
if __name__ == '__main__':
    asyncio.run(main()); print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
