"""Check of the stakes and readings left out, after closing and opening again, in a real browser: python3 tests/contact.py
The map, the electrode log and the table of readings must say the same before and after, also in a saved file and in a square survey.
Needs Python Playwright with Chromium. Exit code 1 = failed."""
import asyncio, pathlib, sys
from playwright.async_api import async_playwright

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent)
bad = []
OFF = "S.readings.filter(d=>!d.active).map(d=>d.seq)"
STAKES = "S.electrodes.map(e=>[e.rc,e.checked])"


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
                    await pg.wait_for_timeout(400)  # before a scan the program checks the stakes by itself
                    await pg.wait_for_function("!S.checking", timeout=30000)

                async def reopen():
                    await pg.reload()
                    await enter('last')

                async def untick(row):  # as the user does it: a press on the box in the table
                    await pg.evaluate("openModal('tbl')")
                    await pg.locator('#modalBody tbody tr').nth(row).locator('input').click()

                await pg.goto((ROOT / 'index.html').as_uri())
                await enter('new_gps')
                await pg.evaluate("runContactCheck()")
                await pg.wait_for_function("!S.checking", timeout=30000)
                a = await pg.evaluate(STAKES)
                check(f'{t}: the check marks every stake, one is poor', all(c for _, c in a) and any(r > 5 for r, _ in a), a)
                await pg.evaluate("S.simSpeed=999;startSurveyScan()")
                await pg.wait_for_function("!S.scanning&&S.scanIdx>=S.readings.length", timeout=30000)
                # after a scan nothing is checked again by itself, so the colours must come from what was saved
                await reopen()
                check(f'{t}: the check of the stakes comes back with its colours', await pg.evaluate(STAKES) == a, await pg.evaluate(STAKES))
                i = next(k for k, (r, _) in enumerate(a) if r > 5)
                await pg.evaluate("i=>onElectrodeClick(i)", i)
                await reopen()
                q = await pg.evaluate(STAKES)
                check(f'{t}: a wetted stake stays good', q[i] == [0.82, True], q)

                await untick(2)
                await untick(5)
                n = await pg.evaluate("[S.scanIdx,repActive().length,document.getElementById('liveRms')?.textContent]")
                await reopen()
                o = await pg.evaluate(OFF)
                check(f'{t}: unticked readings stay left out', o == [3, 6], o)
                check(f'{t}: progress, report and misfit are the same', await pg.evaluate("[S.scanIdx,repActive().length,document.getElementById('liveRms')?.textContent]") == n, n)
                await pg.evaluate("openModal('tbl')")
                box = await pg.evaluate("[...modalBody.querySelectorAll('tbody input')].slice(0,7).map(c=>c.checked)")
                check(f'{t}: the table shows the same ticks', box == [True, True, False, True, True, False, True], box)
                await untick(2)  # ticked again
                await reopen()
                check(f'{t}: a reading ticked again counts again', await pg.evaluate(OFF) == [6], await pg.evaluate(OFF))

                # a saved file, then another survey, then the file again; and a file of an older version
                await pg.evaluate("quickSaveNow('T1')")
                await pg.evaluate("rebuildSurvey(false)")
                check(f'{t}: a new survey starts with every reading and unchecked stakes', await pg.evaluate(OFF) == [] and not any(c for _, c in await pg.evaluate(STAKES)))
                k = "getSavedFiles().findIndex(f=>f.name==='T1')"
                await pg.evaluate(f"loadSavedSurvey({k})")
                check(f'{t}: a saved file opens with its ticks and stakes', await pg.evaluate(OFF) == [6] and all(c for _, c in await pg.evaluate(STAKES)), await pg.evaluate(OFF))
                await pg.evaluate(f"(()=>{{const L=getSavedFiles(),f=L[{k}];delete f.off;f.electrodes.forEach(e=>delete e.checked);storeFiles(L);loadSavedSurvey({k})}})()")
                check(f'{t}: an older file still opens, its scan had checked the stakes', await pg.evaluate(OFF) == [] and all(c for _, c in await pg.evaluate(STAKES)))
                await pg.evaluate(f"(()=>{{const L=getSavedFiles();L[{k}].off={{0:5,7:['x'],z:null}};storeFiles(L);loadSavedSurvey({k})}})()")
                check(f'{t}: a damaged list does no harm', await pg.evaluate("S.readings.length>0&&S.readings.every(d=>d.active)"))

                # square: a saved line keeps its ticks when it is opened again and after closing
                await pg.evaluate("S.scanIdx=0;Object.assign(S.grid,{on:true,n:4,gap:5});gridInvalidate();gridGoto(0)")
                for line in (0, 1):
                    await pg.evaluate("S.simSpeed=999;startSurveyScan()")
                    await pg.wait_for_function("!S.scanning && !!S.grid.lines[S.grid.cur]", timeout=30000)
                    await untick(line + 1)
                    await pg.evaluate("closeModal(true);gridSaveLine()")
                L = "S.grid.lines.map(l=>l?l.filter(d=>!d.active).map(d=>d.seq):0)"
                await pg.evaluate("gridGoto(0)")
                x = await pg.evaluate(f"[{OFF},{L}]")
                check(f'{t}: square: a saved line opens with its ticks', x[0] == [2] and x[1][:2] == [[2], [3]], x)
                await untick(7)
                await reopen()
                x = await pg.evaluate(f"[S.grid.cur,{OFF},{L}]")
                check(f'{t}: square: every line comes back with its ticks', x[0] == 0 and x[1] == [2, 8] and x[2][:2] == [[2, 8], [3]], x)
                check(f'{t}: no errors', not err, err[:3])
                await pg.close()
        await b.close()
    print('failed:', ', '.join(bad) if bad else 'none')
    sys.exit(1 if bad else 0)

asyncio.run(main())
