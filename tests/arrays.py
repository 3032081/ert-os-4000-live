"""Array geometry check for ERT OS 4000. Run from any folder: python3 tests/arrays.py
Works out every reading again from its four electrodes and compares: geometric factor K, its sign for the order A, B, M, N, and the
median depth of investigation (half of the signal of uniform ground comes from above it; Edwards 1977). No part of index.html is
used for the reference values. It does not test the simulated ground or the drawn section. Exit code 1 = failed."""
import asyncio, math, pathlib, re, sys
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
            for arr in ('wenner', 'schlum', 'dipole', 'gradient', 'wenner_beta', 'wenner_gamma', 'pole_dipole', 'pole_pole', 'new_pole_pole', 'reciprocal', 'full_matrix'):
                R = await pg.evaluate(READ, [n, arr]); r, a, t = R['r'], R['a'], f'{n} electrodes, {arr}: '
                k = [factor(terms(d, a)) for d in r]; z = [median_depth(terms(d, a)) for d in r]; q = [d['z'] / v for d, v in zip(r, z)]
                check(t + 'has readings at the asked spacing', len(r) > 0 and a == 10, (len(r), a))
                check(t + 'K', all(abs(d['k'] * (2 if arr == 'new_pole_pole' else 1) / abs(v) - 1) < .005 for d, v in zip(r, k))) # two electrodes: pi d
                check(t + 'K is positive for A, B, M, N', all(v > 0 for v in k), f'{sum(v < 0 for v in k)} of {len(k)} negative')
                check(t + 'depth', all(abs(v - 1) < .02 for v in q), f'shown / true from {min(q):.2f} to {max(q):.2f}, mean {sum(q) / len(q):.2f}')
                if arr != 'gradient': check(t + 'greatest depth is reachable', R['reach'] <= max(z) * 1.03, f"claims {R['reach']:.1f} m, deepest reading {max(z):.1f} m")
        # new pole-pole reader: known ground and earthing in, the same out; refuses to guess when it cannot know
        G = [150 + i * 37 % 90 for i in range(16)]
        def device(rho, a, e): return [round(G[i] + G[i + j] - rho / (math.pi * j * a) + e * math.sin((i + 17 * j) * 12.7), 2) for j in range(1, 16) for i in range(16 - j)]
        solve = "([v,a])=>{const r=nppSolve(v,16,a);return {rho:r.rho,err:r.err,sure:r.sure,G:r.G,open:r.open,bad:!!r.bad,weak:r.weak}}"
        o = await pg.evaluate(solve, [device(100, 1, 0), 1]); check('new pole-pole: finds ground and earthing', o['sure'] and abs(o['rho'] - 100) < 1 and all(abs(x - y) < .1 for x, y in zip(o['G'], G)), o)
        o = await pg.evaluate(solve, [device(100, 1, .3), 1]); check('new pole-pole: true value inside the stated doubt', abs(o['rho'] - 100) <= o['err'] * 1.5, o)
        o = await pg.evaluate(solve, [device(100, 10, 5), 10]); check('new pole-pole: gives no number when it cannot separate', not o['sure'], o)
        v = device(100, 1, 0); v[0] = 1000; o = await pg.evaluate(solve, [v, 1]); check('new pole-pole: open circuit left out', o['open'] == 1 and abs(o['rho'] - 100) < 1, o)
        o = await pg.evaluate("[nppParse(Array(120).fill('12.50').join('\\r\\n')).n, nppParse('hello\\n1.00\\n2.00').err, nppSolve(Array(120).fill(1000),16,1).bad, nppListen.toString().includes('write')]"); check('new pole-pole: reads 120 lines, refuses a part, all open, never writes', o == [16, 2, True, False], o)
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
