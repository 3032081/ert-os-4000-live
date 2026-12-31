"""Check of the grips and panels Control, Tasks and Injection method, in a real browser: python3 tests/panels.py
No grip covers another one or the button of the side drawer, a panel never covers the header, its height follows the mouse, and places and sizes come back.
Needs Python Playwright with Chromium. Exit code 1 = failed."""
import asyncio, pathlib, sys
from playwright.async_api import async_playwright

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent)
bad = []
# the Control grip is hidden since 2026-12-29 (owner): the side panel's button opens it
GRIPS = {'botTaskbarBody': 'btnTaskbarBelow', 'arrGuideBody': 'btnArrGuide'}
TOOLS = r"""window.T_ = {
  boxes:() => ['btnLineToolsToggle','btnTaskbarBelow','btnArrGuide','drawerEdgeBtn'].map(i => [i, document.getElementById(i).getBoundingClientRect()]).filter(x => x[1].width),
  over(){ const R = T_.boxes(), o = []; R.forEach((a, i) => R.forEach((b, j) => { if(j <= i) return; const x = Math.min(a[1].right, b[1].right) - Math.max(a[1].left, b[1].left), y = Math.min(a[1].bottom, b[1].bottom) - Math.max(a[1].top, b[1].top); if(x > 1 && y > 1) o.push(a[0] + '/' + b[0] + ' ' + Math.round(x) + 'x' + Math.round(y)); }));
    const h = topHdr.getBoundingClientRect().bottom; R.slice(0, 3).forEach(([n, r]) => { if(r.left < -1 || r.right > innerWidth + 1 || r.top < h - 1 || r.bottom > innerHeight + 1) o.push(n + ' outside'); }); return o; },
  all(){ const keep = JSON.stringify(DOCK), o = [], S4 = ['top','bottom','left','right'], ids = Object.keys(DOCK); let n = 0; // every choice of sides, at several places
    for(const a of S4) for(const b of S4) for(const c of [...S4, 'next']) for(const at of [[.5,.5,.5],[0,.5,1],[1,1,1],[.2,.6,.4],[0,0,0]]){
      [a, b, c].forEach((s, i) => { const d = DOCK[ids[i]]; d.at = at[i]; if(s === 'next') d.next = 'botTaskbarBody'; else { d.side = s; if(i === 2) delete d.next; } });
      dockSync(); n++; const v = T_.over(); if(v.length) o.push([a, b, c, at.join()].join(' ') + ': ' + v.join()); }
    const k = JSON.parse(keep); ids.forEach(i => { delete DOCK[i].next; Object.assign(DOCK[i], k[i]); }); dockSync(); return [n, o.length, o.slice(0, 4)]; },
  panel(i){ const h = topHdr.getBoundingClientRect(), e = dockEl(i).getBoundingClientRect(); return { head:h.bottom, top:e.top, bottom:e.bottom, h:e.height, left:e.left, right:e.right }; }
}"""


def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info, flush=True)
    if not ok:
        bad.append(name)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, h, ui in ((1280, 720, ''), (1366, 768, ''), (1920, 1080, ''), (1920, 1080, '150'), (390, 844, '')):
            for lang in ('ar', 'en'):
                pg = await b.new_page(viewport={'width': w, 'height': h})
                err, t = [], f'{lang} {w}{" at " + ui + "%" if ui else ""}'
                pg.on('pageerror', lambda e: err.append(str(e)))
                await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())

                async def enter():
                    await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
                    await pg.evaluate("l=>{enterApp('new_gps');HELP.set({on:false});setLanguage(l)}", lang)
                    await pg.wait_for_function("_entered", timeout=30000)
                    await pg.evaluate(TOOLS)
                    await pg.wait_for_timeout(700)

                async def drag(sel, x, y):  # as the user does it, with the mouse
                    q = await pg.locator(sel).bounding_box()
                    await pg.mouse.move(q['x'] + q['width'] / 2, q['y'] + q['height'] / 2)
                    await pg.mouse.down()
                    await pg.mouse.move(q['x'] + q['width'] / 2 + (20 if x > q['x'] else -20), q['y'] + q['height'] / 2 + (20 if y > q['y'] else -20), steps=3)
                    await pg.mouse.move(x, y, steps=6)
                    await pg.mouse.up()
                    await pg.wait_for_timeout(80)

                async def still(i):  # the panel has finished opening
                    await pg.evaluate("async i=>{const e=dockEl(i);await Promise.all(e.getAnimations().map(a=>a.finished.catch(()=>0)));await new Promise(r=>setTimeout(r,260))}", i)

                await pg.goto((ROOT / 'index.html').as_uri())
                await enter()
                if ui:
                    await pg.evaluate("u=>SCR.set({ui:u})", ui)
                    await pg.wait_for_timeout(300)
                check(f'{t}: grips apart at the start', not await pg.evaluate("T_.over()"), await pg.evaluate("T_.over()"))
                head = await pg.evaluate("topHdr.getBoundingClientRect().bottom")
                await drag('#btnArrGuide', w / 2, head + 5)
                check(f'{t}: Injection method dragged to the middle of the top covers no other grip', not await pg.evaluate("T_.over()"), await pg.evaluate("T_.over()"))
                for side, x, y in (('left', 4, h * .6), ('right', w - 4, h * .6), ('bottom', w / 2, h - 4)):
                    for g in GRIPS.values():
                        await drag('#' + g, x, y)
                    check(f'{t}: both dragged to the {side}', not await pg.evaluate("T_.over()"), await pg.evaluate("T_.over()"))
                n = await pg.evaluate("T_.all()")
                check(f'{t}: {n[0]} arrangements without a covered grip', n[1] == 0, n)

                # panels at the bottom: automatic size, drag of the height, a size kept from a taller window
                for i, g in GRIPS.items():
                    await pg.locator('#' + g).click()
                    await still(i)
                    a = await pg.evaluate("i=>T_.panel(i)", i)
                    check(f'{t}: {i} at the bottom leaves the header free', a['top'] >= a['head'] and a['bottom'] <= h, a)
                    z = await pg.evaluate("i=>{const r=DOCK_RZ[i].b.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}", i)
                    await pg.mouse.move(*z)
                    await pg.mouse.down()
                    await pg.mouse.move(z[0], z[1] + 90, steps=5)
                    await pg.wait_for_timeout(60)
                    q = await pg.evaluate("i=>T_.panel(i)", i)
                    await pg.mouse.up()
                    check(f'{t}: {i} height follows the mouse', abs(q['top'] - (z[1] + 90)) < 9 and abs(q['bottom'] - a['bottom']) < 2, (z, a, q))
                    await pg.evaluate("i=>{const s=_loadDockSizes()[i]||{l:20,w:700};s.h=3000;_saveDockSize(i,s);dockOpen(i,false);dockOpen(i,true)}", i)
                    q = await pg.evaluate("i=>T_.panel(i)", i)
                    check(f'{t}: {i} with a height kept from a taller window leaves the header free', q['top'] >= q['head'] and q['bottom'] <= h, q)
                    await pg.evaluate("i=>{dockResetSize(i);dockOpen(i,false)}", i)

                # the same drag on a panel at the top still moves its lower edge
                await pg.evaluate("()=>{Object.values(DOCK).forEach(d=>{d.side='top'});dockSync();dockOpen('botTaskbarBody',true)}")
                await still('botTaskbarBody')
                a = await pg.evaluate("T_.panel('botTaskbarBody')")
                z = await pg.evaluate("(()=>{const r=DOCK_RZ.botTaskbarBody.b.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
                await pg.mouse.move(*z)
                await pg.mouse.down()
                await pg.mouse.move(z[0], z[1] - 60, steps=5)
                await pg.mouse.up()
                q = await pg.evaluate("T_.panel('botTaskbarBody')")
                check(f'{t}: a panel at the top moves its lower edge', abs(q['bottom'] - (z[1] - 60)) < 9 and abs(q['top'] - a['top']) < 3, (z, a, q))
                await pg.evaluate("dockOpen('botTaskbarBody',false)")

                # the button of the side drawer dragged onto a grip, then everything after closing and opening
                right = lang == 'ar'
                for g in GRIPS.values():
                    await drag('#' + g, w - 4 if right else 4, h * .7)
                await drag('#drawerEdgeBtn', w - 8 if right else 8, h * .6)
                check(f'{t}: drawer button dragged among the grips', not await pg.evaluate("T_.over()"), await pg.evaluate("T_.over()"))
                txt = await pg.evaluate("Object.values(DOCK).map(d=>{const b=document.getElementById(d.btn);return [b.textContent,b.scrollHeight-b.clientHeight,b.scrollWidth-b.clientWidth]}).filter(x=>x[1]>1||x[2]>1)")
                check(f'{t}: names fit in their grips', not txt, txt)
                if w in (390, 1280) and lang == 'en':  # the longest names, in short grips
                    lg = await pg.evaluate("""async()=>{const o=[];for(const l of ['ar','fr','es','de','tr','ru','zh','ja','ko','pt','it','nl','pl','id','uk','vi']){setLanguage(l);await new Promise(r=>setTimeout(r,60));for(const s of ['right','left','top']){Object.values(DOCK).forEach(d=>{d.side=s});dockSync();for(const d of Object.values(DOCK)){const b=document.getElementById(d.btn);if(b.scrollHeight>b.clientHeight+1||b.scrollWidth>b.clientWidth+1)o.push([l,s,b.textContent,b.offsetWidth,b.offsetHeight,b.scrollWidth,b.scrollHeight].join(' '))}const v=T_.over();if(v.length)o.push(l+s+v)}}setLanguage('en');Object.values(DOCK).forEach(d=>{d.side='left'});dockSync();return o}""")
                    check(f'{t}: names fit in short grips in every language', not lg, lg)
                was = await pg.evaluate("T_.boxes().map(x=>[x[0],Math.round(x[1].left),Math.round(x[1].top)])")
                await pg.reload()
                await enter()
                now = await pg.evaluate("T_.boxes().map(x=>[x[0],Math.round(x[1].left),Math.round(x[1].top)])")
                check(f'{t}: places come back after closing', not await pg.evaluate("T_.over()") and all(abs(x[1] - y[1]) <= 3 and abs(x[2] - y[2]) <= 3 for x, y in zip(was, now)), (was, now))
                check(f'{t}: no page errors', not err, err)
                await pg.close()
        await b.close()
    print('failed:', ', '.join(bad) or 'none')
    sys.exit(1 if bad else 0)

asyncio.run(main())
