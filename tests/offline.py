"""The program when its server is down, with a real service worker: python3 tests/offline.py
The page must open from the saved copy when the server answers 503, as it does without a network, and
the «offline copy» file must be complete or not be handed over at all. Needs Python Playwright with Chromium."""
import asyncio, functools, http.server, pathlib, sys, threading
from playwright.async_api import async_playwright

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent)
DOWN = set()  # '*' = everything answers 503, or a part of a path
bad = []


def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info, flush=True)
    if not ok:
        bad.append(name)


class H(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if '*' in DOWN or any(d in self.path for d in DOWN):
            self.send_error(503)
        else:
            super().do_GET()

    def log_message(self, *a):
        pass


async def main():
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{srv.server_port}/index.html'
    async with async_playwright() as p:
        b = await p.chromium.launch()
        c = await b.new_context(viewport={'width': 1366, 'height': 768})
        pg = await c.new_page()
        await pg.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url else r.abort())
        ready = "typeof ERT_LIBRARY==='object'&&getComputedStyle(document.getElementById('splashActions')).display!='none'"
        await pg.goto(url)
        await pg.wait_for_function(ready, timeout=60000)
        await pg.evaluate("navigator.serviceWorker.ready.then(()=>1)")
        await pg.wait_for_function("(async()=>!!navigator.serviceWorker.controller&&!!(await caches.match('./manuals/book-references.js'))&&!!(await caches.match('./index.html')))()", timeout=60000)

        whole = await pg.evaluate("standaloneHtml().then(h=>[h.length>4e6,/<script src=\"(vendor|manuals)\\//.test(h)])")
        check('offline copy holds its libraries and books', whole == [True, False], whole)

        # one part missing: nothing is downloaded and the message names the part
        await pg.evaluate("(async()=>{for(const k of await caches.keys()){const c=await caches.open(k);for(const r of await c.keys())if(r.url.includes('book-references'))await c.delete(r)}})()")
        DOWN.add('book-references')
        said = await pg.evaluate("""(async()=>{const o=[],al=alert,ck=HTMLAnchorElement.prototype.click;window.alert=t=>o.push(t);HTMLAnchorElement.prototype.click=function(){o.push('file')};
          await downloadStandaloneOfflineHtml();window.alert=al;HTMLAnchorElement.prototype.click=ck;return o})()""")
        check('an incomplete offline copy is not handed over', len(said) == 1 and 'book-references' in said[0], said)
        DOWN.clear()
        await pg.reload()
        await pg.wait_for_function(ready, timeout=60000)

        DOWN.add('*')
        r = await pg.goto(url)
        try:
            await pg.wait_for_function(ready, timeout=60000)
            ok = await pg.evaluate("window.ERT_BOOKS.REFS.length>0")
        except Exception as e:
            ok = str(e)[:120]
        check('server answers 503: the saved copy opens, with its books', r.status == 200 and ok is True, (r.status, ok))
        await b.close()
    srv.shutdown()


asyncio.run(main())
print('\nfailed:', bad or 'none', flush=True)
sys.exit(1 if bad else 0)
