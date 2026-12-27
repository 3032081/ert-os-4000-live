"""Check of the line that is chosen on the map with its start and end, in a real browser: python3 tests/line.py
The last electrode must stand at the chosen point, and the message, the panel and the report must give the same length.
Needs Python Playwright with Chromium. Exit code 1 = failed."""
import asyncio, pathlib, re, sys
from playwright.async_api import async_playwright

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent)
LANGS = ['fr', 'es', 'de', 'tr', 'ru', 'zh', 'ja', 'ko', 'pt', 'it', 'nl', 'pl', 'id', 'uk', 'vi']
bad = []
# start, then an end point at a distance and direction from it, as the user picks them on the map
PICK = """([d,b])=>{const p={lat:30,lon:31},q=offsetLL(p.lat,p.lon,b,d);applyStartAndEndPoints(p,q);
 const e=S.electrodes,z=e[e.length-1];return {off:distanceLL(z,q),len:distanceLL(e[0],z),L:(S.count-1)*spM(),az:S.azDeg,a:S.spacingVal,box:document.getElementById('inpSpacing').value,
 msg:document.getElementById('statusBanner').textContent,info:document.getElementById('lineInfoTxt').textContent}}"""


def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info, flush=True)
    if not ok:
        bad.append(name)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, h in ((1280, 720), (1366, 768), (1920, 1080)):
            for lang in ('ar', 'en'):
                pg = await b.new_page(viewport={'width': w, 'height': h})
                err, t = [], f'{lang} {w}'
                pg.on('pageerror', lambda e: err.append(str(e)))
                await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())

                async def enter(how):
                    await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
                    await pg.evaluate("([l,h])=>{enterApp(h);HELP.set({on:false});setLanguage(l)}", [lang, how])
                    await pg.wait_for_function("_entered&&!S.checking", timeout=30000)

                await pg.goto((ROOT / 'index.html').as_uri())
                await enter('new_gps')
                await pg.evaluate("document.getElementById('selCount').value='64';rebuildSurvey(false)")
                for d, az in ((250, 89.49), (250, 359.8), (120, 0), (400, 200.51), (40, 45.25)):
                    r = await pg.evaluate(PICK, [d, az])
                    # the spacing is a whole centimetre: half of one for each of the 63 gaps at most, and a few centimetres of direction
                    check(f'{t}: {d} m at {az}: the last electrode is at the chosen point', r['off'] < 63 * .005 + .05, r)
                    check(f'{t}: {d} m at {az}: the direction is kept', abs((r['az'] - az + 180) % 360 - 180) < .02 and 0 <= r['az'] < 360, r)
                    n = f"{r['L']:.2f}m"
                    check(f'{t}: {d} m at {az}: message, panel and map give one length', n in r['msg'] and 'L=' + n in r['info'] and abs(r['len'] - r['L']) < .02 and '✅' in r['msg'], r)
                r = await pg.evaluate(PICK, [1, 90])
                check(f'{t}: too short for the electrodes: it is said, with the real length', '⚠' in r['msg'] and '3.15m' in r['msg'] and '1.00m' in r['msg'] and '0.05m' in r['msg'], r)
                if lang == 'en':
                    await pg.wait_for_timeout(120)
                    m = await pg.evaluate("document.getElementById('statusBanner').textContent")
                    check(f'{t}: the warning is English', 'too short' in m and '3.15m' in m and not re.search('[؀-ۿ]', m), m)
                await pg.evaluate("setLanguage(document.documentElement.lang)")
                r = await pg.evaluate(PICK, [250, 89.49])
                # the arrows of the direction keep the fraction, the slider gives whole degrees
                check(f'{t}: one step of the direction is one step', await pg.evaluate("(stepAzimuth(5),stepAzimuth(-5),S.azDeg)") == r['az'] and await pg.evaluate("(setAzimuth('17'),S.azDeg)") == 17)
                check(f'{t}: past the north it starts again', await pg.evaluate("(setAzimuth(359.5),stepAzimuth(1),S.azDeg)") == .5)
                # a spacing that is refused does not stay in the box
                for sel in ('#inpSpacing', '[data-sync="inpSpacing"]'):
                    v = await pg.evaluate("""s=>{const e=document.querySelector(s);e.value='0.1';e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));return [e.value,document.getElementById('inpSpacing').value,S.spacingVal]}""", sel)
                    check(f'{t}: a refused spacing leaves the box ({sel})', float(v[0]) == float(v[1]) == v[2] >= .25, v)
                    v = await pg.evaluate("""s=>{const e=document.querySelector(s);e.value='4.5';e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));return S.spacingVal}""", sel)
                    check(f'{t}: a good spacing is used ({sel})', v == 4.5, v)
                r = await pg.evaluate(PICK, [250, 89.49])
                html = await pg.evaluate("buildAiReportHtml(getClientMeta(),runAiInterpretation())")
                check(f'{t}: the report has the same length and direction', f"{r['L']:.1f} m" in html and f"{r['az']}°" in html)
                e = await pg.evaluate("(saveLastSession(),S.electrodes.map(e=>[e.lat,e.lon]))")
                await pg.reload()
                await enter('last')
                g = await pg.evaluate("S.electrodes.map(e=>[e.lat,e.lon])")
                check(f'{t}: after closing every electrode is where it was', len(g) == 64 and max(abs(a - c) for x, y in zip(e, g) for a, c in zip(x, y)) < 2e-7 and await pg.evaluate("S.azDeg") == r['az'])
                if w == 1280 and lang == 'en':
                    await pg.wait_for_timeout(2000)  # the check of the stakes that starts by itself writes there too
                    await pg.wait_for_function("!S.checking", timeout=30000)
                    for l in LANGS:
                        await pg.evaluate("l=>setLanguage(l)", l)
                        m = (await pg.evaluate(PICK, [1, 90]))
                        await pg.wait_for_timeout(120)
                        m = await pg.evaluate("document.getElementById('statusBanner').textContent")
                        num = [x.replace(',', '.') for x in re.findall(r'\d+(?:\.\d+)?', m)]
                        check(f'{l}: the warning is in its language with its numbers in order', num == ['1.00', '64', '0.05', '3.15'] and 'too short' not in m and not re.search('[؀-ۿ]', m), m)
                check(f'{t}: no errors', not err, err[:3])
                await pg.close()
        await b.close()
    print('failed:', ', '.join(bad) if bad else 'none')
    sys.exit(1 if bad else 0)

asyncio.run(main())
