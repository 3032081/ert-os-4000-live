"""No button of the rows goes out of its row or of the screen: both looks, languages, sizes of icons, the longest words."""
from playwright.sync_api import sync_playwright
import os, sys
URL = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')); bad = []
J = """()=>{const o=[];for(const s of ROWFIT.SEL){const e=document.querySelector(s);if(!e||!e.offsetWidth)continue;const v=ROWFIT.over(e);if(v>2)o.push(s+' +'+Math.round(v));const L=[...e.querySelectorAll('.btn')].filter(b=>b.offsetWidth).map(b=>[b.id||b.textContent.trim().slice(0,12),b.getBoundingClientRect()]);for(const [n,r] of L)if(r.left<-1||r.right>innerWidth+1)o.push(n+' out of the screen');const m=Math.min(...L.map(q=>q[1].height));if(m<17)o.push(s+' too small '+m)}return o}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    for w, h in ((1536, 730), (1280, 640), (1366, 650)):
        p = b.new_page(viewport=dict(width=w, height=h)); p.on('pageerror', lambda e: bad.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto(URL); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); p.evaluate("applySplashPreset('void');enterApp('new_gps');HELP.set({on:false});COLOR_UI.setPal('res2d');setMiniMode('3d')")
        for look in ('2d', '3d'):
            p.evaluate("l=>LOOK.set(l)", look)
            for l in ('ar', 'de', 'ru', 'en') if w != 1366 else ('ar', 'ru'):
                for z in (1, 1.5) if l in ('ar', 'de') else (1,):
                    p.evaluate("([l,z])=>{if(document.documentElement.lang!==l)setLanguage(l);LOOK.size(z*100)}", [l, z]); p.wait_for_timeout(700); o = p.evaluate(J); print('ok ' if not o else 'BAD', w, look, l, z, o, flush=True); o and bad.append((w, look, l, z, o))
                    if (w, look, l, z) == (1536, '2d', 'ar', 1.5) or (w, look, l, z) == (1536, '2d', 'ar', 1): p.screenshot(path=f'/tmp/rf_{z}.png')
        p.close()
    b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
