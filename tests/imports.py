"""Files that come from outside, in a real browser: python3 tests/imports.py
The viewer of real readings (CSV) and the import of places (KML) must read a number whole or refuse it,
never change it silently. Needs Python Playwright with Chromium."""
import asyncio, pathlib, sys
from playwright.async_api import async_playwright

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent)
bad = []


def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info, flush=True)
    if not ok:
        bad.append(name)


def kml(*places):
    marks = ''.join(f'<Placemark><name>P{i}</name><Point><coordinates>{c}</coordinates></Point></Placemark>' for i, c in enumerate(places))
    return f'<?xml version="1.0"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document>{marks}</Document></kml>'


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1366, 'height': 768})
        said = []

        async def dialog(d):
            said.append(d.message)
            await d.accept()
        pg.on('dialog', dialog)
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
        await pg.goto((ROOT / 'index.html').as_uri())
        await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
        await pg.evaluate("enterApp('new_gps');HELP.set({on:false})")

        async def csv(text):  # through the window, as the user does it
            await pg.evaluate("_csv=null;localStorage.removeItem(userKey('ert_os_csv_read_v1'));openModal('csv_read')")
            await pg.select_option('#csvMode', 'm')
            await pg.set_input_files('input[onchange="csvLoad(this)"]', {'name': 't.csv', 'mimeType': 'text/csv', 'buffer': text.encode()})
            await pg.wait_for_timeout(250)
            return await pg.evaluate("_csv?{rho:_csv.rows.map(r=>r.rho),bad:_csv.bad,line:_csv.rows.map(r=>r.line)}:null")

        h = 'A,B,M,N,rho\n'
        ok = '0,3,1,2,40\n'
        for name, text, want, refused in [
            ('plain numbers', h + '0,3,1,2,12.5\n', [12.5], 0),
            ('decimal comma between quotes', h + '0,3,1,2,"12,5"\n', [12.5], 0),
            ('0,125 between quotes is a decimal', h + '0,3,1,2,"0,125"\n', [0.125], 0),
            ('1,234 between quotes may be two numbers: refused', h + ok + '0,3,1,2,"1,234"\n', [40], 1),
            ('decimal comma without quotes makes a column too many: refused', h + ok + '0,3,1,2,12,5\n', [40], 1),
            ('empty columns at the end are not an error', h + '0,3,1,2,12.5,,\n', [12.5], 0),
            ('quoted title and numbers', '"A","B","M","N","rho"\n"0","3","1","2","12.5"\n', [12.5], 0),
            ('semicolon with decimal comma', 'A;B;M;N;rho\n0;3;1;2;12,5\n', [12.5], 0),
            ('columns divided by spaces', 'A B M N rho\n0 3 1 2 12.5\n', [12.5], 0),
            ('a comma inside the name of a line', 'Line,A,B,M,N,rho\n"L1, east",0,3,1,2,12.5\n', [12.5], 0),
            ('missing first number does not move the others', 'A\tB\tM\tN\trho\tI\n0\t3\t1\t2\t40\t5\n\t3\t1\t2\t50\t5\n', [40], 1),
        ]:
            r = await csv(text)
            check('csv: ' + name, r and [round(v, 6) for v in r['rho']] == want and r['bad'] == refused, r)

        # the file that the program itself exports is read back with the same numbers
        own = await pg.evaluate("""(()=>{closeModal(true);S.scanIdx=S.readings.length;const t=_buildSurveyCsvStr(),r=csvParse(t,'n',spM());
          return {err:r.err||'',n:(r.rows||[]).length,bad:r.bad,sim:r.sim,head:t.split('\\n').slice(0,4).join(' / ').slice(0,300)}})()""")
        check('csv: the own file of the program is read back whole', not own['err'] and own['n'] > 0 and own['bad'] == 0 and own['sim'], own)

        async def places(text):
            await pg.evaluate("setSavedPins([]);openModal('g_account')")
            said.clear()
            await pg.set_input_files('input[onchange="importKmlToSavedPins(this)"]', {'name': 't.kml', 'mimeType': 'application/xml', 'buffer': text.encode()})
            await pg.wait_for_timeout(400)
            return await pg.evaluate("[getSavedPins().map(x=>[x.lon,x.lat]),document.getElementById('statusBanner').textContent]")

        got, msg = await places(kml('31,,0', '31,95,0', '200,30,0', '31', '31.5,30.25,0', ' 32.5, -10 '))
        check('kml: only places with a real position enter', sorted(got) == [[31.5, 30.25], [32.5, -10]], got)
        check('kml: the refused ones are counted for the user', '2' in msg and '4' in msg, msg)
        got, msg = await places(kml('31.5,30.25,0'))
        check('kml: a good file has the message it had', got == [[31.5, 30.25]] and 'ورُفض' not in msg and '1' in msg, msg)
        got, msg = await places('this is not a map file')
        check('kml: a file that is not KML is refused with a message', got == [] and len(said) == 1, (said, msg))
        await pg.evaluate("setLanguage('tr')")
        got, msg = await places(kml('31,,0', '31.5,30.25,0'))
        check('kml: the message is in the language of the page', 'KML' in msg and not any('\u0600' <= c <= '\u06ff' for c in msg), msg)
        # rho is a resistivity (ohm metre): a resistance in that column would give wrong numbers
        for lang, word in (('uk', 'питомий опір (rho)'), ('ru', 'удельное сопротивление (rho)')):
            await pg.evaluate(f"setLanguage('{lang}')")
            await csv('A,B,x\n0,3,1\n')
            r = await pg.evaluate("[document.getElementById('modalBody').innerText,document.getElementById('guardNote').innerText]")
            check(f'csv: the window and the refusal ask for resistivity, not resistance ({lang})', all(word in x for x in r), r)
        await b.close()


asyncio.run(main())
print('\nfailed:', bad or 'none', flush=True)
sys.exit(1 if bad else 0)
