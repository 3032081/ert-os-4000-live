"""Regression check for ERT OS 4000. Run from any folder: python3 tests/smoke.py
Needs Python Playwright with Chromium. The map library, network and serial port are replaced by stand-ins,
so it does not prove real map tiles, GPS, Google sign-in or a real microcontroller. Exit code 1 = something failed."""
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
SIZES = [(1280, 720), (1366, 768), (1920, 1080), (400, 800)]
WINDOWS = ['S:home','S:lang','S:scan','S:screen','S:maps','S:sound','S:google','S:time','S:lock','S:offline','S:tools','mcu','g_account','saved_pins','save_pin','files','ai_report','csv_read','grid','rc','tbl','crv','about','safe','update','power']
MAP = r"""(()=>{const V={getContainer:()=>document.getElementById('map'),getCanvas:()=>document.createElement('canvas'),getElement:()=>document.createElement('div'),project:()=>({x:100,y:100}),unproject:()=>({lng:31,lat:31}),getZoom:()=>15,getPitch:()=>0,getBearing:()=>0,getLngLat:()=>({lng:31,lat:31}),getCenter:()=>({lng:31,lat:31}),getSource:()=>undefined,getLayer:()=>undefined};
class C{constructor(){return P}} const P=new Proxy({},{get:(t,k)=>k==='then'||typeof k==='symbol'?undefined:(V[k]||(()=>P))});window.maplibregl=new Proxy({},{get:()=>C});})();window.qrcode=()=>({addData(){},make(){},createSvgTag:()=>'',createImgTag:()=>''});"""
GEO = """Object.defineProperty(navigator,'geolocation',{value:{clearWatch(){},watchPosition(a,b){window._ok=()=>a({coords:{latitude:30.05,longitude:31.23,accuracy:4}});return 1}}})"""
SER = """window.sent=[];Object.defineProperty(navigator,'serial',{value:{getPorts:()=>Promise.resolve([]),requestPort:()=>Promise.resolve({readable:{getReader:()=>({read:()=>new Promise(()=>{}),cancel(){},releaseLock(){}})},writable:{getWriter:()=>({write(u){sent.push(new TextDecoder().decode(u));return Promise.resolve()},releaseLock(){}})},open(){return Promise.resolve()},close(){return Promise.resolve()},getInfo:()=>({usbVendorId:0x9999,usbProductId:1})})}});"""
LEFT = r"""(()=>{const a=[],w=document.createTreeWalker(document.querySelector('.modal'),4);while(w.nextNode()){const e=w.currentNode;if(/[\u0600-\u06ff]/.test(e.data)&&e.parentElement.offsetParent&&e.parentElement.tagName!=='OPTION')a.push(e.data.trim())}document.querySelectorAll('.modal input').forEach(i=>{if(/[\u0600-\u06ff]/.test(i.value+i.placeholder)&&i.offsetParent)a.push(i.value||i.placeholder)});const r=document.querySelector('.modal').getBoundingClientRect();return [a,r.top<0||r.bottom>innerHeight+1]})()"""
MAIN = r"""(()=>{const a=[],w=document.createTreeWalker(document.body,4);while(w.nextNode()){const e=w.currentNode,p=e.parentElement;if(/[\u0600-\u06ff]/.test(e.data)&&!p.closest('script,style,[data-raw],.lang-pick,.lang-menu')&&p.getClientRects().length)a.push(e.data.trim())}return a})()"""
bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info)
    if not ok: bad.append(name)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def page(w, h, lang):
            c = await b.new_context(viewport={'width': w, 'height': h}); pg = await c.new_page(); pg.er = []
            pg.on('pageerror', lambda e: pg.er.append(str(e)[:200])); pg.on('dialog', lambda d: asyncio.ensure_future(d.dismiss()))
            await pg.add_init_script(GEO); await pg.add_init_script(SER)
            async def route(r):
                u = r.request.url
                if 'maplibre-gl.js' in u: await r.fulfill(body=MAP, content_type='text/javascript')
                elif u.startswith(('file:', 'data:', 'blob:')): await r.continue_()
                else: await r.abort()
            await pg.route('**/*', route); await pg.goto(APP)
            await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000)
            if lang != 'ar': await pg.evaluate(f"setLanguage('{lang}')")
            await pg.evaluate("enterApp('new_gps')"); await pg.wait_for_timeout(1200); await pg.evaluate("_ok()"); return pg
        for w, h in SIZES:
            pg = await page(w, h, 'ar'); check(f'opens at {w}x{h}', not pg.er, pg.er); await pg.context.close()
        for lang in ('ar', 'en', 'fr'):
            pg = await page(1366, 768, lang)
            await pg.evaluate("S.simSpeed=999;S.checking=false;startSurveyScan()"); await pg.wait_for_timeout(900)
            check(f'{lang}: scan finishes', await pg.evaluate("S.readings.length>0&&!S.scanning"))
            if lang != 'ar': left = await pg.evaluate(MAIN); check(f'{lang}: main screen has no Arabic', not left, left[:8])
            check(f'{lang}: product name is not cut in the header', await pg.evaluate("(e=>e.scrollWidth<=e.clientWidth+1)(document.querySelector('.brand-txt'))"))
            if lang not in ('ar', 'en'):
                miss = await pg.evaluate(f"L10N.missing('{lang}')")
                if miss: print(f'note {lang}: {len(miss)} phrases still show in English', miss[:5])
            await pg.evaluate("S.simSpeed=1;startSurveyScan();S.scanIdx=20"); before = await pg.evaluate("[S.targetDepthM,S.count,S.arr,S.spacingVal]")
            await pg.evaluate("document.querySelector('[onclick^=setQuickDepth]').click();selCount.value='64';selCount.dispatchEvent(new Event('change',{bubbles:true}))")
            check(f'{lang}: depth and electrodes locked in a scan', before == await pg.evaluate("[S.targetDepthM,S.count,S.arr,S.spacingVal]") and await pg.evaluate("S.scanIdx>=20&&selCount.value==String(S.count)"))
            await pg.evaluate("S.simSpeed=999"); await pg.wait_for_timeout(700)
            for m in WINDOWS:
                await pg.evaluate(f"S.settingsPage='{m[2:]}';openModal('settings')" if m[:2] == 'S:' else f"openModal('{m}')"); await pg.wait_for_timeout(300)
                left, out = await pg.evaluate(LEFT); check(f'{lang}: window {m}', not out and not (lang != 'ar' and left), (left[:5], 'outside the screen' if out else ''))
            check(f'{lang}: no page errors', not pg.er, pg.er); await pg.context.close()
        pg = await page(1366, 768, 'ar'); html = await pg.evaluate("buildAiReportHtml(getClientMeta(),runAiInterpretation())") if await pg.evaluate("buildAiReportHtml.length>=2") else await pg.evaluate("String(buildAiReportHtml())")
        check('report keeps the simulation notice', 'محاكاة' in html and 'ليست نتائج ميدانية' in html); await pg.context.close()
        await b.close()
asyncio.run(main())
print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
