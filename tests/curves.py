"""The curves window and the table of readings in a real browser: python3 tests/curves.py
Every reading stands at its real depth or distance, only what was measured is shown, unticked readings are left out.
Needs Python Playwright with Chromium. Exit code 1 = failed."""
import asyncio, pathlib, sys
from playwright.async_api import async_playwright

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent)
bad = []
# notes what is drawn: points (arc), corners of lines and texts of each canvas
SPY = """(()=>{const P=CanvasRenderingContext2D.prototype;window._d={};const g=c=>_d[c.canvas.id]||(_d[c.canvas.id]={arc:[],line:0,txt:[]});
for(const [f,k] of [['arc',(o,a)=>o.arc.push([a[0],a[1]])],['lineTo',o=>o.line++],['fillText',(o,a)=>o.txt.push(String(a[0]))]]){const q=P[f];P[f]=function(...a){if(/^c[1-4]$/.test(this.canvas.id))k(g(this),a);return q.apply(this,a)}}})()"""


def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info, flush=True)
    if not ok:
        bad.append(name)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, h in ((1280, 720), (1366, 768), (1920, 1080)):
            for lang in ('ar', 'en', 'ru'):
                pg = await b.new_page(viewport={'width': w, 'height': h})
                err, t = [], f'{lang} {w}'
                pg.on('pageerror', lambda e: err.append(str(e)))
                await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
                await pg.add_init_script(SPY)  # before the page, so that it sees the texts after translation
                await pg.goto((ROOT / 'index.html').as_uri())
                await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
                await pg.evaluate("l=>{enterApp('new_gps');HELP.set({on:false});setLanguage(l)}", lang)

                async def show(idx, js=''):
                    await pg.evaluate("([i,js])=>{S.scanIdx=i;eval(js);_d={};openModal('crv')}", [idx, js])
                    await pg.wait_for_timeout(250)
                    return await pg.evaluate("({d:_d,w:SCR.rect(document.getElementById('c2')).width,n:S.readings.length})")

                r = await show(4, "S.readings.slice(0,5).forEach((d,i)=>{d.x=d.z=[0,1,2,10,100][i];d.rho=100+20*i})")
                want = [32 + x / 10 * (r['w'] - 42) for x in (0, 1, 2, 10)]
                for c in ('c1', 'c2'):
                    got = [a[0] for a in r['d'][c]['arc']]
                    check(f'{t}: {c} has the 4 measured readings at their real places', len(got) == 4 and all(abs(a - q) < .6 for a, q in zip(got, want)), (got, want))
                x = ' '.join(r['d']['c2']['txt'])
                check(f'{t}: the fifth reading is not shown, the unit is resistivity', '160.0' in x and '180' not in x and {'ar': 'أوم·م', 'en': 'Ω·m', 'ru': 'Ом·м'}[lang] in x and '10.0' in x, x)
                r = await show(4, "S.readings[3].active=false")
                check(f'{t}: an unticked reading is left out', len(r['d']['c2']['arc']) == 3, r['d']['c2'])
                r = await show(1, "S.readings[3].active=true")
                check(f'{t}: one reading is one point', len(r['d']['c2']['arc']) == 1)
                r = await show(4, "S.readings.slice(0,4).forEach(d=>d.active=false)")
                check(f'{t}: without readings nothing is invented', not r['d']['c1']['txt'] and not r['d']['c2']['arc'] and not r['d']['c3']['txt'], r['d'])
                r = await show(r['n'], "S.readings.forEach(d=>d.active=true)")
                check(f'{t}: after the scan every reading is there', len(r['d']['c1']['arc']) == len(r['d']['c2']['arc']) == r['n'], (r['n'], len(r['d']['c2']['arc'])))
                box = await pg.locator('#c2').bounding_box()
                await pg.evaluate("_d={}")
                await pg.mouse.move(box['x'] + box['width'] - 12, box['y'] + box['height'] - 20)  # the last place, lowest value there
                x = await pg.evaluate("({t:_d.c2.txt.at(-1),v:(()=>{const m=Math.max(...S.readings.map(d=>d.x));return [Math.min(...S.readings.filter(d=>d.x===m).map(d=>d.rho)).toFixed(1),m.toFixed(1)]})()})")
                check(f'{t}: the mouse shows value and place of the reading', all(v in x['t'] for v in x['v']), x)
                for idx, rows in ((4, 4), (0, 60), (r['n'], min(250, r['n']))):
                    n = await pg.evaluate("i=>{S.scanIdx=i;openModal('tbl');return modalBody.querySelectorAll('tbody tr').length}", idx)
                    check(f'{t}: the table at {idx} shows only measured readings', n == rows, n)
                # a long survey: scrolling to the end brings the later readings, and the tick of the last one works
                n = await pg.evaluate("()=>{document.getElementById('selCount').value=48;rebuildSurvey();S.scanIdx=S.readings.length;openModal('tbl');return S.readings.length}")
                tr = pg.locator('#modalBody tbody tr')
                first = await tr.count()
                for _ in range(12):
                    if await tr.count() >= n:
                        break
                    await tr.last.scroll_into_view_if_needed()
                    await pg.wait_for_timeout(200)
                same = await pg.evaluate("[...modalBody.querySelectorAll('tbody tr')].every((r,i)=>+r.cells[1].textContent===S.readings[i].seq)")
                await tr.last.locator('input').click()
                off = await pg.evaluate("[S.readings.at(-1).active,S.readings.filter(d=>!d.active).length]")
                check(f'{t}: every reading of a long survey can be reached and unticked', n > 1000 and first == 250 and await tr.count() == n and same and off == [False, 1], (n, first, await tr.count(), same, off))
                check(f'{t}: no errors', not err, err[:3])
                await pg.close()
        await b.close()
    print('failed:', ', '.join(bad) if bad else 'none')
    sys.exit(1 if bad else 0)

asyncio.run(main())
