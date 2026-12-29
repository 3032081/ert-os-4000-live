from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
files=['index.html','manifest.webmanifest','icon.svg']+[p.relative_to(root).as_posix() for pattern in ['manuals/*.js','vendor/**/*.js','vendor/**/*.css'] for p in root.glob(pattern)]
with ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root))) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch()
    ctx=browser.new_context()
    page=ctx.new_page()
    page.goto('http://127.0.0.1:%s/manifest.webmanifest'%server.server_port)
    page.evaluate("async()=>{await navigator.serviceWorker.register('/sw.js');await navigator.serviceWorker.ready}")
    page.wait_for_function("!!navigator.serviceWorker.controller")
    ctx.set_offline(True)
    server.shutdown()
    for path in files:
        assert page.evaluate("""async path=>{
            const res=await fetch('/'+path,{cache:'no-store'});
            const data=await res.arrayBuffer();
            return res.ok && data.byteLength;
        }""",path)==(root/path).stat().st_size,path
    browser.close()
