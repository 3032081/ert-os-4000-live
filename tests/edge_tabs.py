"""The two tabs of the map frame (distance, kind of work) stand whole on an edge: never under the operation bar, never on another button, after any pull, size or reopening."""
from playwright.sync_api import sync_playwright
import os, sys
URL = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html'))
CK = """()=>{const o=[],h=floatBot.offsetParent.getBoundingClientRect(),bar=document.getElementById('fieldActionBar').getBoundingClientRect(),B=[...document.querySelectorAll('.dock-grip,#drawerEdgeBtn,.g-ctrls>*,#groundView .gwp')].filter(e=>e.offsetWidth).map(e=>[e.id||e.className,e.getBoundingClientRect()]);for(const i of TABS.IDS){const e=document.getElementById(i);if(!e.offsetWidth){o.push(i+' hidden');continue}const r=e.getBoundingClientRect(),b=e.querySelector('button').textContent;if(r.bottom>Math.min(h.bottom,bar.top)+1||r.top<h.top-1||r.left<h.left-1||r.right>h.right+1)o.push(i+' cut');if(b!=='▸'||!['top','bottom','left','right'].includes(e.dataset.side))o.push(i+' arrow '+b+e.dataset.side);const t=e.querySelector('#lineInfoTxt,#wgHeadTitle').getBoundingClientRect();if(t.bottom>r.bottom+1||t.top<r.top-1)o.push(i+' text cut');for(const [n,q] of [...B,...TABS.IDS.filter(k=>k!==i).map(k=>[k,document.getElementById(k).getBoundingClientRect()])])if(r.left<q.right-1&&r.right>q.left+1&&r.top<q.bottom-1&&r.bottom>q.top+1)o.push(i+' on '+n)}return o}"""
bad = []; note = lambda *a: (print(*a), bad.append(a) if a[-1] else None)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    for w, h, dpr, lang in ((1536, 730, 1.25, 'ar'), (1280, 720, 1, 'de')):
        c = b.new_context(viewport=dict(width=w, height=h), device_scale_factor=dpr); p = c.new_page(); p.on('pageerror', lambda e: bad.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto(URL)
        # places of an older version, in the middle and under the bar
        p.evaluate("localStorage.setItem('ert_os_float_pos_v1',JSON.stringify({floatBot:{left:900,top:420,edge:''},workGuideCard:{left:600,top:430,edge:''}}))")
        def start():
            p.reload(); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); p.evaluate("l=>{setLanguage(l);applySplashPreset('void');enterApp('new_gps');HELP.set({on:false});setScreen('map')}", lang); p.wait_for_timeout(1500)
        start(); note(w, lang, 'start', p.evaluate(CK))
        for m in ('map', 'black', 'ground'):
            p.evaluate("m=>setScreen(m)", m); p.wait_for_timeout(900); f = p.evaluate("(()=>{const r=floatBot.offsetParent.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})()"); mid = (f[1] + f[3]) / 2
            for i, x, y in (('floatBot', f[0] + 3, mid), ('workGuideCard', f[2] - 3, mid), ('floatBot', (f[0] + f[2]) / 2, f[1] + 3), ('workGuideCard', (f[0] + f[2]) / 2, mid), ('floatBot', (f[0] + f[2]) / 2, f[3] + 90)):
                r = p.locator('#' + i).bounding_box(); p.mouse.move(r['x'] + r['width'] / 2, r['y'] + r['height'] / 2); p.mouse.down(); p.mouse.move((r['x'] + x) / 2, (r['y'] + y) / 2, steps=3); p.mouse.move(x, y, steps=4); p.mouse.up(); p.wait_for_timeout(250); note(w, m, i, p.evaluate("i=>document.getElementById(i).dataset.side", i), p.evaluate(CK))
            for _ in range(3): p.evaluate("cycleMiniHeight()"); p.wait_for_timeout(400); note(w, m, 'size', p.evaluate(CK))
        p.wait_for_timeout(300)
        for i in p.evaluate("GWP.IDS") + ['floatBot', 'workGuideCard']: # open, press beside: closes
            p.click(f'#{i} .gwp-o'); p.wait_for_timeout(300); o = p.evaluate("i=>document.getElementById(i).classList.contains('cp-collapsed')", i); p.screenshot(path=f'/tmp/et{w}_{i}.png') if w > 1300 else None
            q = p.evaluate("i=>{const g=groundView.getBoundingClientRect(),r=document.getElementById(i).getBoundingClientRect();for(let x=g.left+120;x<g.right-60;x+=40)for(let y=g.top+60;y<g.bottom-50;y+=25)if((x<r.left-20||x>r.right+20)&&document.elementFromPoint(x,y)?.closest('#groundView')&&!document.elementFromPoint(x,y).closest('button,.gwp'))return [x,y]}", i); p.mouse.click(*q); p.wait_for_timeout(300); note(w, 'press beside', i, [o] if o or not p.evaluate("i=>document.getElementById(i).classList.contains('cp-collapsed')", i) else [])
        for i in ('floatBot', 'workGuideCard'): # small and back
            p.click(f'#{i} .gwp-x'); o = p.evaluate("i=>document.getElementById(i).classList.contains('gwp-h')", i); note(w, 'small', i, p.evaluate(CK)); p.click(f'#{i} b'); note(w, 'small and back', i, [o] if not o or p.evaluate("i=>document.getElementById(i).classList.contains('gwp-h')", i) else [])
        side = p.evaluate("JSON.stringify(TABS.at())"); start(); note(w, 'kept', side != p.evaluate("JSON.stringify(TABS.at())") and ['lost'] or []); note(w, 'reopened', p.evaluate(CK))
        for i in ('floatBot', 'workGuideCard'): # a press on the words opens, the arrow closes
            p.click('#' + i + (' #lineInfoTxt' if i == 'floatBot' else ' #wgHeadTitle')); o = p.evaluate("i=>document.getElementById(i).classList.contains('min')", i); p.click(f'#{i} #' + ('btnHudMin' if i == 'floatBot' else 'btnWgToggle')); note(w, 'open and close', i, [o] if o or not p.evaluate("i=>document.getElementById(i).classList.contains('min')", i) else [])
        p.evaluate("TABS.reset()"); note(w, 'reset', p.evaluate(CK)); p.screenshot(path=f'/tmp/et{w}.png'); c.close()
    b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
