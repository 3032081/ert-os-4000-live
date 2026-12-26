"""References booklet check for ERT OS 4000: python3 tests/references.py [--shots folder]
Every reference has its part, its place in the program and an https link; the button to our chapter lands on it; the link opens in a new
page; print keeps the links. It does not open the links themselves: that needs the internet. Exit code 1 = failed."""
import asyncio, pathlib, re, sys
from playwright.async_api import async_playwright
APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri(); bad = []
SHOTS = sys.argv[sys.argv.index('--shots') + 1] if '--shots' in sys.argv else None
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info)
    if not ok: bad.append(name)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, h in ((1280, 720), (1366, 768), (1920, 1080), (390, 844)):
            c = await b.new_context(viewport={'width': w, 'height': h}); pg = await c.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e)[:200]))
            await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort()); await pg.goto(APP)
            await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000)
            await pg.evaluate("enterApp('new_gps')")
            for l in ('ar', 'en'):
                t = f'{w} {l}: '; await pg.evaluate("l=>{setLanguage(l);openModal('manual');ERT_LIBRARY.select('references')}", l); await pg.wait_for_timeout(250)
                r = await pg.evaluate("""()=>{const d=document.getElementById('libDocBody'),R=ERT_BOOKS.REFS.flatMap(g=>g.list),c=[...d.querySelectorAll('.lib-ref')],A=[...d.querySelectorAll('.lib-ref a')];
                  return {n:R.length,c:c.length,miss:R.filter(r=>!r.t||!r.by||!r.p[0]||!r.p[1]||!r.w[0]||!r.w[1]||!['part','abstract','named','tool','term','old','driver'].includes(r.read)||!/^https:\\/\\/\\S+$/.test(r.u)).map(r=>r.t),same:A.every((a,i)=>a.getAttribute('href')===R[i].u&&a.target==='_blank'&&a.rel.includes('noopener')),dup:R.length-new Set(R.map(r=>r.u)).size,
                  txt:d.innerText,wide:d.scrollWidth-d.clientWidth,out:c.some(x=>x.scrollWidth>x.clientWidth+1),heads:d.querySelectorAll('.lib-sec').length,g:ERT_BOOKS.REFS.length,print:ERT_LIBRARY.buildPrintableHtml(true)}}""")
                check(t + 'every reference is shown once, complete, with its own link', r['n'] == r['c'] and r['n'] >= 30 and not r['miss'] and r['same'] and not r['dup'] and r['heads'] == r['g'], {k: v for k, v in r.items() if k not in ('txt', 'print')})
                check(t + 'nothing leaves its card', r['wide'] <= 1 and not r['out'], [r['wide'], r['out']])
                if l == 'en': check(t + 'no Arabic', not re.search('[\u0600-\u06ff]', r['txt']))
                check(t + 'print keeps all links', r['print'].count('<a class="btn btn-gold" href="https://') == r['n'])
                if SHOTS: await pg.screenshot(path=f'{SHOTS}/ref_{w}_{l}.png')
                go = await pg.evaluate("""async()=>{const o=[];for(const r of ERT_BOOKS.REFS.flatMap(g=>g.list).filter(r=>r.at)){ERT_LIBRARY.select('references');ERT_LIBRARY.go(...r.at);await new Promise(f=>requestAnimationFrame(f));
                  const h=document.getElementById(r.at[0]+'_ch_'+r.at[1]),d=document.getElementById('libDocBody').getBoundingClientRect(),y=h&&h.getBoundingClientRect();if(!h||y.top>d.bottom-20||y.bottom<d.top)o.push(r.t)}return o}""")
                check(t + 'every button lands on its chapter', not go, go)
                q = await pg.evaluate("()=>{ERT_LIBRARY.onSearch('Loke');const n=[...document.querySelectorAll('.lib-nav-item')].map(x=>x.getAttribute('onclick')).join();ERT_LIBRARY.onSearch('');closeModal();return n}")
                check(t + 'search finds a reference', "'references'" in q, q)
            check(f'{w}: no page errors', not er, er); await c.close()
        await b.close()
    print('\nfailed:', ', '.join(bad) or 'none'); sys.exit(bool(bad))
asyncio.run(main())
