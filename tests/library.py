"""The library in a real browser: python3 tests/library.py
Search, the index of every booklet, and that print and download give the booklet that is on the screen, or nothing when the
search finds nothing. Not tested: real printing. Needs Python Playwright with Chromium. Exit code 1 = failed."""
import asyncio, pathlib, sys
from playwright.async_api import async_playwright

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent)
bad = []


def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info, flush=True)
    if not ok:
        bad.append(name)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1280, 'height': 720}, accept_downloads=True)
        err, files = [], []
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.on('download', lambda d: files.append(d))
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
        await pg.goto((ROOT / 'index.html').as_uri())
        await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
        await pg.evaluate("enterApp('new_gps');HELP.set({on:false});window.open=()=>null")  # no print window: the program downloads the booklet in its place

        async def press(what):  # True = the button can be pressed; then the name and text of the file it gives
            files.clear()
            btn = pg.locator(f'.lib-bar button[onclick="ERT_LIBRARY.{what}"]')
            if await btn.is_disabled():
                return None
            await btn.click()
            for _ in range(40):
                if files:
                    return files[0].suggested_filename, pathlib.Path(await files[0].path()).read_text(encoding='utf-8')
                await pg.wait_for_timeout(100)
            return None

        one, every = ('downloadHtml(true)', 'printManual(true)'), ('downloadHtml(false)', 'printManual(false)', 'downloadTxt(false)')
        for l in ('ar', 'en'):
            await pg.evaluate("l=>{setLanguage(l);openModal('manual');ERT_LIBRARY.onSearch('');ERT_LIBRARY.select('operation')}", l)
            faults = await pg.evaluate("""()=>{const o=[];for(const d of ERT_LIBRARY.docs){let v;try{v=d.body()}catch(e){o.push(d.id+': '+e.message);continue}
              if(typeof v!=='string'||v.length<200){o.push(d.id+': its text is '+typeof v);continue}
              try{ERT_LIBRARY.select(d.id)}catch(e){o.push(d.id+': '+e.message);continue} if(libDocBody.innerText.trim().length<200)o.push(d.id+': empty')}
              for(const q of ['wenner','python'])try{ERT_LIBRARY.onSearch(q);if(!libNavList.querySelector('.lib-nav-item'))o.push('no result: '+q)}catch(e){o.push('search '+q+': '+e.message)}
              ERT_LIBRARY.onSearch('');return o}""")
            check(f'{l}: every booklet opens and the search works', not faults, faults)
            await pg.evaluate("ERT_LIBRARY.select('arrays')")
            link=pg.locator('#libDocBody .lib-toc a').filter(has_text='مختبر اختيار المصفوفة' if l=='ar' else 'Array selection lab')
            await link.first.click()
            body=await pg.locator('#libDocBody').text_content()
            check('array lab '+l, all(v in body for v in ['2.47%', '26.67%', '3.33%', '10.1111/j.1365-2478.2004.00423.x']))
            await pg.evaluate("ERT_LIBRARY.select('operation')")
            title = await pg.evaluate("l=>ERT_LIBRARY.docs.find(d=>d.id==='field').t[l==='ar'?0:1]", l)
            await pg.fill('.lib-search', 'no_match_fixture_47853')
            empty = await pg.evaluate("!libDocBody.innerText.trim()&&!libNavList.querySelector('.lib-nav-item')")
            check(f'{l}: a search without a result shows no booklet', empty)
            for w in one:
                r = await press(w)
                check(f'{l}: and {w} gives no other booklet', r is None, r and r[0])
            for w in every:
                r = await press(w)
                check(f'{l}: the whole library is still given by {w}', r and 'Complete_Library' in r[0] and len(r[1]) > 100000, r and r[0])
            await pg.fill('.lib-search', '')
            await pg.locator(".lib-nav-item[onclick*=\"'field'\"]").click()
            for w in one:
                r = await press(w)
                check(f'{l}: {w} gives the booklet on the screen', r and 'Manual_field' in r[0] and title.replace('&', '&amp;') in r[1], r and r[0])
            q = 'Edwards'
            await pg.fill('.lib-search', q)
            s = await pg.evaluate("q=>({act:document.querySelectorAll('.lib-nav-item.act').length,has:libDocBody.innerText.toLowerCase().includes(q.toLowerCase())})", q)
            r = await press(one[0])
            check(f'{l}: a search with results opens one that holds the word, and gives the same one', s == {'act': 1, 'has': True} and r and q in r[1], s)
            await pg.fill('.lib-search', '')
            broken = await pg.evaluate("""async()=>{const o=[];for(const d of ERT_LIBRARY.docs){ERT_LIBRARY.select(d.id);await new Promise(r=>setTimeout(r,60));
              const L=[...libDocBody.querySelectorAll('.lib-toc a')];if(!L.length)o.push(d.id+': no index');
              for(const a of L){const t=document.getElementById(a.getAttribute('href').slice(1));if(!t||!libDocBody.contains(t))o.push(d.id+' '+a.getAttribute('href'))}
              for(const a of [L[0],L[L.length>>1],L[L.length-1]]){if(!a)continue;const t=document.getElementById(a.getAttribute('href').slice(1));if(!t)continue;a.click();await new Promise(r=>setTimeout(r,20));
                const y=t.getBoundingClientRect().top,B=libDocBody.getBoundingClientRect();if(y<B.top-3||y>B.bottom)o.push(d.id+' not reached: '+a.textContent)}}
              return {n:ERT_LIBRARY.docs.length,o}}""")
            check(f'{l}: every title of the index of {broken["n"]} booklets has its section, and a press reaches it', not broken['o'], broken['o'][:12])
            await pg.evaluate("closeModal(true)")
        check('no page errors', not err, err[:3])
        await b.close()
    print('\nfailed:', bad or 'none')
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    asyncio.run(main())
