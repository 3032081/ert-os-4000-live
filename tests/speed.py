"""Speed and size check for ERT OS 4000 with 128 electrodes and a full square of 33 lines: python3 tests/speed.py
Downloads the real ZIP bundle, opens it and compares it with what the program built. The time limits are wide, because
computers differ: they only catch a return of the old slowness. The map is off. Exit code 1 = something failed."""
import asyncio, io, json, pathlib, sys, zipfile
from playwright.async_api import async_playwright

APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
SQUARE = """([n, lines]) => { selCount.value = String(n); selArray.value = 'full_matrix'; inpTargetDepth.value = 500; S.targetDepthM = 500; rebuildSurvey(false); S.unsaved = false;
  gridApply('on', true); gridApply('n', lines); const t = performance.now(); for(let i = 0; i < lines; i++){ S.scanIdx = S.readings.length; gridSaveLine(); }
  return { ms:performance.now() - t, done:gridDone(), readings:S.grid.lines.reduce((a, l) => a + l.length, 0) }; }"""
STEP = """() => { S.scanIdx = S.readings.length >> 1; const t = performance.now(); for(let i = 0; i < 10; i++){ updateQualityBar(); drawAllMapLayers(); drawMiniSection(); refreshTomoViews(); } return (performance.now() - t) / 10; }"""
WATCH = "() => { window._long = 0; new PerformanceObserver(l => l.getEntries().forEach(e => _long = Math.max(_long, e.duration))).observe({ entryTypes:['longtask'] }); }"
bad = []


def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, info, flush=True)
    if not ok:
        bad.append(name)


async def bundle(pg):
    async with pg.expect_download(timeout=90000) as d:
        await pg.evaluate("() => { exportAllFormatsBundle(); }")
    return pathlib.Path(await (await d.value).path()).read_bytes()


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for (w, h), lang, n, lines in [((1280, 720), 'ar', 16, 5), ((1366, 768), 'en', 16, 5), ((1366, 768), 'ar', 128, 33), ((1920, 1080), 'en', 128, 33), ((1920, 1080), 'ar', 16, 5), ((1280, 720), 'en', 16, 5)]:
            c = await b.new_context(viewport={'width': w, 'height': h}, accept_downloads=True)
            pg, er, t = await c.new_page(), [], f'{w}x{h} {lang} {n}x{lines}: '
            pg.on('pageerror', lambda e: er.append(str(e)[:200]))
            pg.on('dialog', lambda d: asyncio.ensure_future(d.dismiss()))
            await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
            await pg.goto(APP)
            await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000)
            await pg.evaluate(f"setLanguage('{lang}');enterApp('new_gps')")
            await pg.wait_for_timeout(600)
            sq = await pg.evaluate(SQUARE, [n, lines])
            check(t + 'square saved', sq['done'] == lines and sq['ms'] < 15000, f"{sq['readings']} readings, {sq['ms']:.0f} ms")
            ms = await pg.evaluate(STEP)
            check(t + 'one scan step fits its 105 ms turn', ms < 105, f'{ms:.1f} ms')
            await pg.evaluate(WATCH)
            raw = await bundle(pg)
            freeze = await pg.evaluate("_long")
            z = zipfile.ZipFile(io.BytesIO(raw))
            check(t + 'ZIP opens, 8 files, no damage', z.testzip() is None and len(z.namelist()) == 8, z.namelist()[:1])
            full = sum(i.file_size for i in z.infolist())
            check(t + 'ZIP is compressed', len(raw) < full * .8 and len(raw) < 45e6, f'{full / 1e6:.1f} -> {len(raw) / 1e6:.1f} MB')
            check(t + 'no long freeze', freeze < 12000, f'{freeze:.0f} ms')
            want = await pg.evaluate("() => buildAllFormatsPackage().files.slice(1, 7).map(f => [f.name, f.data])")
            check(t + 'files in the ZIP are the files built', all(z.read(k).decode() == v for k, v in want))
            j = json.loads(z.read(z.namelist()[7]))
            g = j['state']['grid']
            check(t + 'project copy keeps every reading, without the calculated volume', 'SIMULATION' in j['notice'] and sum(map(len, g['lines'])) == sq['readings'] and 'vol' not in g)
            if n == 16:
                await pg.evaluate("() => { window.CompressionStream = undefined; }")
                z = zipfile.ZipFile(io.BytesIO(await bundle(pg)))
                check(t + 'older browser: plain ZIP', z.testzip() is None and len(z.namelist()) == 8 and all(i.compress_type == 0 for i in z.infolist()))
            check(t + 'no page errors', not er, er)
            await c.close()
        await b.close()

asyncio.run(main())
print('\nfailed:', bad or 'none')
sys.exit(1 if bad else 0)
