"""Array geometry check for ERT OS 4000. Run from any folder: python3 tests/arrays.py
Works out every reading again from its four electrodes and compares: geometric factor K, its sign for the order A, B, M, N, and the
median depth of investigation (half of the signal of uniform ground comes from above it; Edwards 1977). No part of index.html is
used for the reference values. It does not test the simulated ground or the drawn section. Exit code 1 = failed."""
import asyncio, math, pathlib, sys
from playwright.async_api import async_playwright
APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info)
    if not ok: bad.append(name)
def terms(d, a):
    A, B, M, N = [(d[k] - 1) * a for k in 'abmn']
    return [(1, abs(A - M)), (-1, abs(B - M)), (-1, abs(A - N)), (1, abs(B - N))]
def factor(t): return 2 * math.pi / sum(s / r for s, r in t)
def median_depth(t):
    tot = sum(s / r for s, r in t); lo, hi = 0, 3 * max(r for _, r in t)
    for _ in range(60):
        z = (lo + hi) / 2
        if sum(s * (1 / r - 1 / math.sqrt(r * r + 4 * z * z)) for s, r in t) / tot < .5: lo = z
        else: hi = z
    return lo
# published median depths for a = 1: pole-pole 0.867, Wenner 0.519, dipole-dipole n=1 0.416
for name, t, z in (('pole-pole', [(1, 1)], .867), ('Wenner', terms(dict(a=1, m=2, n=3, b=4), 1), .519), ('dipole-dipole', terms(dict(b=1, a=2, m=3, n=4), 1), .416)):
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
            for arr in ('wenner', 'schlum', 'dipole', 'gradient', 'full_matrix'):
                R = await pg.evaluate(READ, [n, arr]); r, a, t = R['r'], R['a'], f'{n} electrodes, {arr}: '
                k = [factor(terms(d, a)) for d in r]; z = [median_depth(terms(d, a)) for d in r]; q = [d['z'] / v for d, v in zip(r, z)]
                check(t + 'has readings at the asked spacing', len(r) > 0 and a == 10, (len(r), a))
                check(t + 'K', all(abs(d['k'] / abs(v) - 1) < .005 for d, v in zip(r, k)))
                check(t + 'K is positive for A, B, M, N', all(v > 0 for v in k), f'{sum(v < 0 for v in k)} of {len(k)} negative')
                check(t + 'depth', all(abs(v - 1) < .02 for v in q), f'shown / true from {min(q):.2f} to {max(q):.2f}, mean {sum(q) / len(q):.2f}')
                if arr == 'full_matrix': check(t + 'greatest depth is reachable', R['reach'] <= max(z) * 1.03, f"claims {R['reach']:.1f} m, deepest reading {max(z):.1f} m")
        await b.close()
asyncio.run(main())
print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
