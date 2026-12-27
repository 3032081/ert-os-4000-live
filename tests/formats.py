"""Export format check for ERT OS 4000. Run from any folder: python3 tests/formats.py
Reads the RES2DINV, RES3DINV and Surfer files back line by line, as laid out in the Res2DInv / Res3DInv manuals (general array 11)
and the Surfer help (one header row, then numeric columns). It does not open them in the programs themselves. Exit code 1 = failed."""
import asyncio, pathlib, shlex, sys
from playwright.async_api import async_playwright
APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
SIZES = [(1280, 720), (1366, 768), (1920, 1080)]
MARK = 'SIMULATION - NOT FIELD RESULTS'
bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info)
    if not ok: bad.append(name)
def read(txt, dim):
    """The values in the order the inversion programs read them; raises when a line is not what the format expects."""
    txt.encode('ascii'); L = txt.split('\r\n'); it = iter(L); f = {'title': next(it)}
    if dim == 3: f['nx'], f['ny'], f['dx'], f['dy'] = int(next(it)), int(next(it)), float(next(it)), float(next(it))
    else: f['dx'] = float(next(it))
    assert next(it) == '11', 'array type'; f['sub'] = int(next(it)); assert dim == 2 or f['sub'] == 0, 'sub-array type'
    assert next(it).startswith('Type of measurement') and next(it) == '0', 'type of measurement'
    n = int(next(it))
    if dim == 2: assert next(it) == '1' and next(it) == '0', 'x-location and I.P. flags'
    f['rows'] = [[float(v) for v in next(it).split()] for _ in range(n)]
    assert all(r[0] in (2, 3, 4) and len(r) == 2 * r[0] + 2 and r[-1] > 0 for r in f['rows']), 'data row'
    rest = [v for v in it if v]; assert rest == ['0'] * 5, 'closing zeros'
    return f
def tried(name, txt, dim, more):
    try: f = read(txt, dim); why = '' if more(f) else {k: v for k, v in f.items() if k != 'rows'} | {'rows': len(f['rows'])}
    except Exception as e: why = repr(e)
    check(name, not why, why)
FILES = "(()=>{const p=buildAllFormatsPackage().files,g=k=>(p.find(f=>f.name.includes(k))||{data:null}).data;return [g('RES2DINV'),g('RES3DINV'),g('Surfer')]})()"
SCAN = "S.simSpeed=999;S.checking=false;startSurveyScan()"
DONE = "!S.scanning&&S.scanIdx>=S.readings.length&&S.readings.length>0"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for (w, h), lang in [(s, l) for s in SIZES for l in ('ar', 'en')]:
            c = await b.new_context(viewport={'width': w, 'height': h}); pg = await c.new_page(); er = []; t = f'{w}x{h} {lang}: '
            pg.on('pageerror', lambda e: er.append(str(e)[:200])); pg.on('dialog', lambda d: asyncio.ensure_future(d.dismiss()))
            await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort()); await pg.goto(APP)
            await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000)
            await pg.evaluate(f"setLanguage('{lang}');enterApp('new_gps')"); await pg.wait_for_timeout(600)
            await pg.evaluate(SCAN); await pg.wait_for_function(DONE, timeout=60000)
            n, k, a = await pg.evaluate("[S.readings.length,S.count,spM()]"); d2, d3, su = await pg.evaluate(FILES)
            omitted = await pg.evaluate(r"""() => {
                const row = S.readings[0], old = row.active;
                try {
                    row.active = false;
                    const pkg = buildAllFormatsPackage();
                    const get = key => pkg.files.find(f=>f.name.includes(key)).data;
                    return [pkg.omitted, +get('RES2DINV').split('\n')[6],
                        get('Surfer').split('\n').length-1, get('Excel_Data').split('\n').length-1,
                        +get('Universal_Analysis').match(/Total Readings\s*:\s*(\d+)/)[1],
                        JSON.parse(get('Project_Backup')).state.readings[0].active];
                } finally { row.active = old; }
            }""")
            check(t + 'excluded row and backup', omitted == [1, n-1, n-1, n-1, n-1, False], omitted)
            tried(t + 'line, RES2DINV', d2, 2, lambda f: MARK in f['title'] and f['dx'] == a and len(f['rows']) == n and max(max(r[1:9:2]) for r in f['rows']) <= (k - 1) * a)
            check(t + 'line: no RES3DINV file', d3 is None)
            ok = await pg.evaluate("(()=>{const q=S.readings.map(r=>r.rho);S.readings[0].rho=0;const t=_buildRes2dinvDat('موقع تجربة');S.readings[0].rho=q[0];return t})()")
            tried(t + 'missing value left out, plain title', ok, 2, lambda f: len(f['rows']) == n - 1 and f['title'] == 'ERT survey - ' + MARK)
            for arr, e in (('pole_dipole', 3), ('pole_pole', 2)): # remote electrodes are left out of the row
                far = await pg.evaluate(f"(()=>{{const o=S.arr;selArray.value='{arr}';rebuildSurvey(false);S.scanIdx=S.readings.length;const t=[_buildRes2dinvDat('x'),S.readings.length];selArray.value=o;rebuildSurvey(false);return t}})()")
                tried(t + arr + ', RES2DINV', far[0], 2, lambda f: len(f['rows']) == far[1] and all(r[0] == e for r in f['rows']))
            # line 4: the number of the array when all readings are of one kind (Res2DInv manual, Appendix A), 0 for a mixture
            for arr, sub in {'wenner': 1, 'pole_pole': 2, 'dipole': 3, 'wenner_beta': 4, 'wenner_gamma': 5, 'pole_dipole': 6, 'schlum': 7, 'gradient': 15, 'full_matrix': 0, 'reciprocal': 0}.items():
                one = await pg.evaluate(f"(()=>{{const o=S.arr;selArray.value='{arr}';rebuildSurvey(false);S.scanIdx=S.readings.length;const t=_buildRes2dinvDat('x');selArray.value=o;rebuildSurvey(false);return t}})()")
                tried(t + arr + f', sub-array {sub}', one, 2, lambda f: f['sub'] == sub)
            await pg.evaluate("gridApply('on',true);gridApply('n',3)")
            for i in range(2): # two of three lines, then stand on the empty third one
                await pg.evaluate(SCAN); await pg.wait_for_function(DONE, timeout=60000); await pg.evaluate("gridSaveLine()"); await pg.wait_for_timeout(100)
            st = await pg.evaluate("({done:gridDone(),cur:S.grid.cur,idx:S.scanIdx,gap:S.grid.gap,n:S.grid.lines.map(l=>l?l.length:0)})"); d2, d3, su = await pg.evaluate(FILES)
            check(t + 'square: two lines saved, third empty', st['done'] == 2 and st['cur'] == 2 and st['idx'] == 0, st)
            tried(t + 'square, RES2DINV holds the last saved line', d2, 2, lambda f: ' - line 2 - ' in f['title'] and len(f['rows']) == st['n'][1])
            reduced = await pg.evaluate(r"""() => {
                const row = S.grid.lines[0][0], old = row.active;
                try { row.active = false; return +_buildRes3dinvDat('test').split('\n')[9]; }
                finally { row.active = old; }
            }""")
            check(t + '3D excludes unchecked reading', reduced == sum(st['n'])-1, reduced)
            tried(t + 'square, RES3DINV', d3, 3, lambda f: f['ny'] == 3 and abs(f['dy'] - st['gap']) < 1e-3 and len(f['rows']) == sum(st['n']) and sorted({r[2] for r in f['rows']}) == [0, round(st['gap'], 4)])
            R = [shlex.split(l) for l in su.split('\r\n')]; check(t + 'square, Surfer', len(R) == sum(st['n']) + 1 and all(len(r) == len(R[0]) and [float(v) for v in r[:-2]] and r[-2] == 'SIMULATION' and float(r[-1]) == -float(r[2]) for r in R[1:]), R[:2])
            check(t + 'no page errors', not er, er); await c.close()
        await b.close()
asyncio.run(main())
print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
