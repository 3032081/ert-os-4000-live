"""Array geometry check for ERT OS 4000. Run from any folder: python3 tests/arrays.py
Works out every reading again from its four electrodes and compares: geometric factor K, its sign for the order A, B, M, N, and the
median depth of investigation (half of the signal of uniform ground comes from above it; Edwards 1977). No part of index.html is
used for the reference values. It does not test the simulated ground or the drawn section. Exit code 1 = failed."""
import asyncio, math, pathlib, random, re, sys
from playwright.async_api import async_playwright
APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info)
    if not ok: bad.append(name)
def terms(d, a):
    return [(g, abs(d[p] - d[q]) * a) for g, p, q in ((1, 'a', 'm'), (-1, 'b', 'm'), (-1, 'a', 'n'), (1, 'b', 'n')) if d[p] and d[q]] # 0 = remote electrode
def factor(t): return 2 * math.pi / sum(s / r for s, r in t)
def median_depth(t):
    tot = sum(s / r for s, r in t); lo, hi = 0, 3 * max(r for _, r in t)
    for _ in range(60):
        z = (lo + hi) / 2
        if sum(s * (1 / r - 1 / math.sqrt(r * r + 4 * z * z)) for s, r in t) / tot < .5: lo = z
        else: hi = z
    return lo
# published median depths for a = 1: pole-pole 0.867, Wenner 0.519, dipole-dipole n=1 0.416
for name, t, z in (('pole-pole', terms(dict(a=1, b=0, m=2, n=0), 1), .867), ('pole-dipole', terms(dict(a=1, b=0, m=2, n=3), 1), .519), ('Wenner beta', terms(dict(b=1, a=2, m=3, n=4), 1), .416), ('Wenner gamma', terms(dict(a=1, m=2, b=3, n=4), 1), .594), ('Wenner', terms(dict(a=1, m=2, n=3, b=4), 1), .519), ('dipole-dipole', terms(dict(b=1, a=2, m=3, n=4), 1), .416)):
    check('method: ' + name, abs(median_depth(t) - z) < .002, median_depth(t))
READ = """([n,arr])=>{selCount.value=n;S.unit='m';inpSpacing.value='10';S.spacingVal=10;S.targetDepthM=9999;selArray.value=arr;rebuildSurvey(false);
return {a:spM(),reach:maxReachM(),r:S.readings.map(d=>({a:d.a,b:d.b,m:d.m,n:d.n,k:d.k,z:d.z}))}}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort()); await pg.goto(APP)
        await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000)
        await pg.evaluate("enterApp('new_gps')"); await pg.wait_for_timeout(600)
        for n in ('16', '64'):
            for arr in ('wenner', 'schlum', 'dipole', 'gradient', 'wenner_beta', 'wenner_gamma', 'pole_dipole', 'pole_pole', 'reciprocal', 'full_matrix'):
                R = await pg.evaluate(READ, [n, arr]); r, a, t = R['r'], R['a'], f'{n} electrodes, {arr}: '
                k = [factor(terms(d, a)) for d in r]; z = [median_depth(terms(d, a)) for d in r]; q = [d['z'] / v for d, v in zip(r, z)]
                check(t + 'has readings at the asked spacing', len(r) > 0 and a == 10, (len(r), a))
                check(t + 'K', all(abs(d['k'] / abs(v) - 1) < .005 for d, v in zip(r, k)))
                check(t + 'K is positive for A, B, M, N', all(v > 0 for v in k), f'{sum(v < 0 for v in k)} of {len(k)} negative')
                check(t + 'depth', all(abs(v - 1) < .02 for v in q), f'shown / true from {min(q):.2f} to {max(q):.2f}, mean {sum(q) / len(q):.2f}')
                if arr != 'gradient': check(t + 'greatest depth is reachable', R['reach'] <= max(z) * 1.03, f"claims {R['reach']:.1f} m, deepest reading {max(z):.1f} m")
        # new pole-pole, R = V / I on two electrodes. The readings below come from formulas written here: point electrodes and small spheres in uniform ground
        G = [250 + i * 37 % 160 for i in range(16)]; rnd = random.Random(7)
        def device(rho, a, noise=.05, body=None, drift=0, back=False):
            P = [(i, i + l) for l in range(1, 16) for i in range(16 - l)]; out = []
            for t, (i, j) in enumerate(P):
                M = rho / (2 * math.pi * (j - i) * a)
                if body: # first-order change of the pole-pole resistance by a sphere (x, depth, radius in spacings, strength); image in the surface included in the factor
                    x, z, rad, f = body; u, v = (x - i, z), (x - j, z); M += f * rho / a * 4 / 3 * math.pi * rad ** 3 / (4 * math.pi ** 2) * (u[0] * v[0] + z * z) / (math.hypot(*u) * math.hypot(*v)) ** 3
                q = (239 - t if back else t) / 239; out.append(G[i] + G[j] - 2 * M + rnd.gauss(0, noise) + drift * ((i * 7 % 5 - 2) + (j * 7 % 5 - 2)) * math.exp(-8 * q))
            return [round(x, 3) for x in out]
        run = "([v,a])=>{const p=nppParse(v.join('\\n')),r=nppRes({v:p.v,p:p.p,n:p.n,a}),t=nppTargets(r);return {n:p.n,passes:p.passes,back:p.back,rho:r.rho,ratio:r.ratio,noise:r.noise,open:r.open,bad:!!r.bad,lost:!!r.lost,t:t.map(k=>[k.x,k.z,k.rho])}}"
        o = await pg.evaluate(run, [device(100, 1), 1]); check('V/I = R: uniform ground gives its resistivity and no target', abs(o['rho'] - 100) < 2 and not o['t'], o)
        o = await pg.evaluate(run, [device(100, 1, body=(5, 1.5, 1.1, 1.5)), 1]); check('V/I = R: void found in its place', bool(o['t']) and abs(o['t'][0][0] - 5) <= 1 and abs(o['t'][0][1] - 1.5) <= .8 and o['t'][0][2] > 110, o)
        o = await pg.evaluate(run, [device(100, 2, body=(10, 1.5, 1.2, -1), noise=.02), 2]); check('V/I = R: wet body found in its place, spacing 2 m', bool(o['t']) and abs(o['t'][0][0] - 20) <= 2 and o['t'][0][2] < 90, o)
        o = await pg.evaluate(run, [device(100, 1, 3, body=(5, 1.5, 1.1, 1.5)), 1]); check('V/I = R: no target when the scatter is too large', not o['t'], o)
        two = device(100, 1, body=(5, 1.5, 1.1, 1.5)) + device(100, 1, body=(5, 1.5, 1.1, 1.5), back=True)[::-1]; o = await pg.evaluate(run, [two, 1]); check('V/I = R: second scan in reverse is recognised', o['passes'] == 2 and o['back'] == 1 and bool(o['t']), o)
        bad1 = 0
        for _ in range(12): o = await pg.evaluate(run, [device(100, 1, drift=1.2) + device(100, 1, drift=1.2, back=True)[::-1], 1]); bad1 += len(o['t'])
        check('V/I = R: contact that settles during the scan gives no false target', bad1 == 0, bad1)
        v = device(100, 1); v[0] = 1000; v[7] = 0; o = await pg.evaluate(run, [v, 1]); check('V/I = R: open circuits left out', o['open'] == 2 and abs(o['rho'] - 100) < 2, o)
        o = await pg.evaluate("[...[28,120,276,240,56].map(n=>nppParse(Array(n).fill('12.50').join('\\r\\n')).n), nppParse('hello\\n1.00\\n2.00').err, !!nppProcess(Array(120).fill(-1),16,1).bad, /writ/i.test(nppListen.toString())]"); check('V/I = R: full sets only, all open refused, never writes to the port', o == [8, 16, 24, 16, 8, 2, True, False], o)
        o = await pg.evaluate("""()=>{selCount.value='32';S.unit='m';inpSpacing.value='10';S.spacingVal=10;S.targetDepthM=40;inpTargetDepth.value=40;selArray.value='wenner';rebuildSurvey(false);const was=[S.arr,S.count,spM(),S.targetDepthM];
          pickView('vi');const on=[S.arr,S.count,spM(),S.readings.length],ord=S.readings.map(d=>[d.a,d.m]).join(' '),want=nppKernel(16).P.map(p=>[p[0]+1,p[1]+1]).join(' '),ohm=S.readings.every(d=>Math.abs(d.v/d.i-d.rho)<.01*d.rho+.01);
          S.scanIdx=3;pickView('2d');const kept=S.arr;S.scanIdx=0;pickView('2d');return {was,on,same:ord===want,ohm,kept,back:[S.arr,S.count,spM(),S.targetDepthM]}}""")
        check('V/I = R: button sets 16 electrodes at 1 m, 120 readings, in the order of the instrument', o['on'] == ['new_pole_pole', 16, 1, 120] and o['same'], o); check('V/I = R: every reading is V over I', o['ohm']); check('V/I = R: refused during a survey, then the earlier survey comes back', o['kept'] == 'new_pole_pole' and o['back'] == o['was'], o)
        # library: every array of the menu has its booklet entry, both languages are pure, and it never touches a survey in progress
        L = await pg.evaluate("""async()=>{const o=[...selArray.options].map(x=>x.value),r={menu:o.filter(k=>!ERT_LIBRARY.arrays[k])};
          for(const l of ['ar','en']){setLanguage(l);r[l]=ERT_LIBRARY.docs.map(d=>ERT_LIBRARY.toText(d)).join(' ')} setLanguage('ar');
          selArray.value='wenner';rebuildSurvey(false);S.scanIdx=3;ERT_LIBRARY.applyArray('pole_pole');r.kept=S.arr==='wenner'&&S.scanIdx===3;S.scanIdx=0;ERT_LIBRARY.applyArray('pole_pole');r.applied=S.arr==='pole_pole';return r}""")
        check('library: every array of the menu is explained', not L['menu'], L['menu'])
        check('library: no Arabic in the English booklets', not re.search('[\u0600-\u06ff]', L['en'])); check('library: simulation notice in every booklet', L['ar'].count('ليست نتائج ميدانية') >= 12 and L['en'].count('NOT FIELD RESULTS') >= 12)
        check('library: no value is undefined or NaN', not re.search('undefined|NaN|Infinity', L['ar'] + L['en'])); check('library: array button refused during a survey, works after', L['kept'] and L['applied'], L)
        # bent line: K and depth from the positions of the electrodes, not from their numbers
        B = await pg.evaluate("""()=>{selCount.value='16';inpSpacing.value='10';S.spacingVal=10;S.targetDepthM=9999;selArray.value='full_matrix';S.bendAmp=0;rebuildSurvey(false);
          const len=()=>S.electrodes.slice(1).map((e,i)=>distanceLL(S.electrodes[i],e)),s=len();S.bendMode='range';S.bendStart=2;S.bendEnd=13;S.bendAmp=40;rebuildSurvey(false);
          const D=(p,q)=>distanceLL(S.electrodes[p-1],S.electrodes[q-1]);const o={straight:s,bent:len(),end:D(1,16),r:S.readings.map(d=>({k:d.k,z:d.z,a:d.a,am:D(d.a,d.m),bm:D(d.b,d.m),an:D(d.a,d.n),bn:D(d.b,d.n)}))};S.bendAmp=0;rebuildSurvey(false);return o}""")
        T = [[(1, d['am']), (-1, d['bm']), (-1, d['an']), (1, d['bn'])] for d in B['r']]
        check('straight line: electrodes at the asked spacing', all(abs(v - 10) < .02 for v in B['straight']), B['straight'])
        check('bent line: is bent', B['end'] < 149, B['end']); check('bent line: K', all(abs(d['k'] / abs(factor(t)) - 1) < .005 for d, t in zip(B['r'], T))); check('bent line: depth', all(abs(d['z'] / median_depth(t) - 1) < .02 for d, t in zip(B['r'], T)))
        same = await pg.evaluate("arrayQuads('reciprocal',16).filter(q=>q.tag==='REC').every(q=>{const o=arrayQuads('reciprocal',16).find(p=>p.a===q.m&&p.b===q.n&&p.m===q.a&&p.n===q.b);return o&&Math.abs(o.z-q.z)<1e-9})")
        check('reciprocal: every pair is measured both ways, same depth', same)
        await b.close()
asyncio.run(main())
print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
