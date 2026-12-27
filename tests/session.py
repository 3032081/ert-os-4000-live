"""Check of the automatic save and of the opening page, in a real browser: python3 tests/session.py
Everything the last use left must come back, also when the program is closed on the opening page, and also when the storage is almost full.
Needs Python Playwright with Chromium. Exit code 1 = failed."""
import asyncio, base64, pathlib, sys
from playwright.async_api import async_playwright

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent)
bad = []
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==')
DET = "['traffic','transit','bike'].map(k=>[GM_DETAILS[k],document.getElementById('gmDet-'+k).classList.contains('on'),mapReady&&map.getLayer('layer-'+k)?map.getLayoutProperty('layer-'+k,'visibility'):null])"
SAVED = "JSON.parse(localStorage.getItem(userKey('ert_os_last_session_v1')))"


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
                # the automatic save of every 6 s would write between two steps on a slow machine; every check here saves by itself
                await pg.add_init_script("(()=>{const f=window.setInterval;window.setInterval=(g,t,...a)=>t===6000?0:f(g,t,...a)})()")
                err, t = [], f'{lang} {w}'
                pg.on('pageerror', lambda e: err.append(str(e)))
                online = [True]

                async def net(r):  # an empty picture for every map tile, so that the map really finishes loading; nothing at all when offline
                    u = r.request.url
                    if u.startswith(('file:', 'data:', 'blob:')):
                        await r.continue_()
                    elif online[0] and 'openfreemap' in u:
                        await r.fulfill(json={'tilejson': '3.0.0', 'tiles': ['https://tiles.invalid/{z}/{x}/{y}.pbf'], 'minzoom': 0, 'maxzoom': 14}, headers={'access-control-allow-origin': '*'})
                    elif online[0] and 'google' in u and 'lyrs' in u:
                        await r.fulfill(body=PNG, content_type='image/png', headers={'access-control-allow-origin': '*'})
                    else:
                        await r.abort()
                await pg.route('**/*', net)

                async def ready():
                    await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)

                async def enter(how):
                    await ready()
                    await pg.evaluate("([l,h])=>{enterApp(h);HELP.set({on:false});setLanguage(l)}", [lang, how])
                    await pg.wait_for_function("_entered", timeout=30000)
                    await pg.wait_for_timeout(900)  # the map turns to its saved view
                    await pg.wait_for_function("!S.checking", timeout=30000)

                await pg.goto((ROOT / 'index.html').as_uri())
                await enter('new_gps')
                has_map = await pg.evaluate("!MAP_WEBGL_UNAVAILABLE")
                if has_map:
                    await pg.wait_for_function("mapReady", timeout=30000)
                # as the user does it: a press on the button of the layers list
                await pg.evaluate("toggleGMapLayersSheet(true)")
                for k in ('traffic', 'bike'):
                    await pg.locator('#gmDet-' + k).click()
                await pg.evaluate("toggleGMapLayersSheet(false);S.flipped=true;setUndergroundStyle('2d');S.calOn=false;setMiniHeightPct(60);S.preset='water'")
                await pg.evaluate("saveLastSession()")
                v = await pg.evaluate(SAVED + ".view")
                want = await pg.evaluate(DET)
                check(f'{t}: two layers are on', [x[0] for x in want] == [True, False, True] and [x[1] for x in want] == [True, False, True], want)

                await pg.reload()
                await ready()  # on the opening page only, then closed again
                await pg.reload()
                await ready()
                g = await pg.evaluate(SAVED + ".view")
                check(f'{t}: closing on the opening page keeps every setting of the view', g == v, [v, g])
                await enter('last')
                if has_map:
                    await pg.wait_for_function("mapReady", timeout=30000)
                    await pg.wait_for_timeout(100)
                check(f'{t}: the layers of the map come back, on the button and on the map', await pg.evaluate(DET) == want, [want, await pg.evaluate(DET)])
                # without internet the map never finishes loading
                online[0] = False
                await pg.reload()
                await enter('last')
                await pg.reload()
                await ready()
                g = await pg.evaluate(SAVED + ".view.det")
                check(f'{t}: a day without internet does not lose the layers', g == v['det'], g)
                online[0] = True
                await pg.reload()
                await enter('last')
                await pg.evaluate("toggleGMapDetail('traffic');saveLastSession()")
                check(f'{t}: a layer switched off is saved as off', await pg.evaluate(SAVED + ".view.det.traffic") is False)

                # storage with room for the session itself but not for its second copy
                await pg.evaluate("S.scanIdx=1;S.unsaved=true;saveLastSession();window.K=userKey('ert_os_last_session_v1')")
                left = await pg.evaluate("""(()=>{localStorage.removeItem(K+'_prev');let n=1<<20,s='';
                  while(n>=64){try{localStorage.setItem('fill',s+'x'.repeat(n));s+='x'.repeat(n)}catch(_){n>>=1}}
                  localStorage.setItem('fill',s.slice(0,-1500));return localStorage.getItem(K).length})()""")
                check(f'{t}: the storage is really too full for a second copy', left > 1500 and await pg.evaluate("(()=>{try{localStorage.setItem(K+'_prev',localStorage.getItem(K));localStorage.removeItem(K+'_prev');return false}catch(_){return true}})()"), left)
                await pg.evaluate("S.scanIdx=7;saveLastSession()")
                check(f'{t}: a full storage still saves the last reading', await pg.evaluate(SAVED + ".scanIdx") == 7, await pg.evaluate(SAVED + ".scanIdx"))
                check(f'{t}: and says that it is saved', '⚠' not in await pg.evaluate("document.getElementById('autosaveTxt').textContent"))
                # the second copy takes the last free place: it gives way, the newest work does not
                await pg.evaluate("localStorage.removeItem('fill');S.scanIdx=8;saveLastSession()")
                check(f'{t}: with room the second copy is there again', await pg.evaluate("JSON.parse(localStorage.getItem(K+'_prev')).scanIdx") == 7)
                await pg.evaluate("""(()=>{let n=1<<20,s='';while(n>=1){try{localStorage.setItem('fill',s+'x'.repeat(n));s+='x'.repeat(n)}catch(_){n>>=1}}
                  S.scanIdx=100;S.electrodes.forEach(e=>e.rc=12345.678901);saveLastSession()})()""")
                check(f'{t}: work that grew is saved in place of the second copy', await pg.evaluate(SAVED + ".scanIdx") == 100, await pg.evaluate(SAVED + ".scanIdx"))
                # nothing fits at all: the old session stays whole and the user is told
                await pg.evaluate("""(()=>{localStorage.removeItem(K+'_prev');let s=localStorage.getItem('fill'),n=1<<20;while(n>=1){try{localStorage.setItem('fill',s+'x'.repeat(n));s+='x'.repeat(n)}catch(_){n>>=1}}
                  S.scanIdx=101;S.electrodes.forEach(e=>e.rc=1234567.8901234);saveLastSession()})()""")
                check(f'{t}: when nothing fits the last session stays whole and it is said', await pg.evaluate(SAVED + ".scanIdx") == 100 and '⚠' in await pg.evaluate("document.getElementById('autosaveTxt').textContent"))
                await pg.evaluate("localStorage.setItem(K,'{\"cut');localStorage.removeItem('fill');localStorage.setItem(K+'_prev','{\"scanIdx\":5}')")
                n = await pg.evaluate("""(()=>{let s='',n=1<<20;while(n>=1){try{localStorage.setItem('fill',s+'x'.repeat(n));s+='x'.repeat(n)}catch(_){n>>=1}}
                  saveLastSession();return getLastSession()?.scanIdx})()""")
                check(f'{t}: a second copy that is the only good one is never removed', n == 5, n)
                check(f'{t}: no errors', not err, err[:3])
                await pg.evaluate("localStorage.clear()")
                await pg.close()
        await b.close()
    print('failed:', ', '.join(bad) if bad else 'none')
    sys.exit(1 if bad else 0)

asyncio.run(main())
