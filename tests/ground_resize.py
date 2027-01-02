"""The realistic ground never goes black when its frame changes its size or the mouse is on the middle line: python3 tests/ground_resize.py"""
import pathlib, sys
from playwright.sync_api import sync_playwright
bad = []
def check(n, ok, x=''):
    print('ok ' if ok else 'BAD', n, x if not ok else '')
    if not ok: bad.append(n)
LIT = "()=>{const c=document.getElementById('gwView'),k=document.createElement('canvas');k.width=40;k.height=20;const x=k.getContext('2d');x.drawImage(c,0,0,40,20);const d=x.getImageData(0,0,40,20).data;let n=0;for(let i=0;i<d.length;i+=4)if(d[i+3]>200&&d[i]+d[i+1]+d[i+2]>90)n++;return n/800}"
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); p = b.new_page(viewport=dict(width=1280, height=720)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto((pathlib.Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); p.evaluate("()=>{applySplashPreset('void');enterApp('new_gps');HELP.set({on:false});S.electrodes.forEach(e=>e.checked=true);S.scanIdx=S.readings.length;setScreen('ground');gridRedraw()}"); p.wait_for_timeout(5000)
    for _ in range(60): # a slow machine needs longer for the first full picture
        if p.evaluate(LIT) > .5: break
        p.wait_for_timeout(1000)
    a = p.evaluate(LIT); check('the ground is drawn', a > .5, a); h = p.evaluate("secSplitter.offsetHeight"); g = p.locator('#secSplitter').bounding_box(); p.mouse.move(g['x'] + 300, g['y'] + 3); p.wait_for_timeout(400); check('the middle line keeps its height under the mouse', p.evaluate("secSplitter.offsetHeight") == h)
    r = p.evaluate("async()=>{const L=" + LIT + ",v=document.getElementById('groundView'),o=[];for(let i=0;i<14;i++){v.style.height=v.style.maxHeight=(260-i*6)+'px';for(let k=0;k<3;k++){await new Promise(requestAnimationFrame);o.push(L())}}v.style.height=v.style.maxHeight='';for(let k=0;k<12;k++){await new Promise(requestAnimationFrame);o.push(L())}return Math.min(...o)}"); check('never black while the size changes', r > a * .6, (r, a))
    C = "()=>{GROUND.draw(false);const c=document.getElementById('gwView'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=0;i<d.length;i+=4)if(d[i]<60&&d[i+1]>110&&d[i+1]<200&&d[i+2]>225)n++;return n}"
    p.evaluate("S.calOn=false;S.scanIdx=S.readings.length-20;S.simSpeed=.0001"); off = p.evaluate(C); p.evaluate("S.scanning=true"); on = p.evaluate(C); check('the blue dots are there while the survey runs', on > off + 25, (off, on))
    q = p.evaluate("()=>{const r=gwView.getBoundingClientRect();return [r.x+r.width*.5,r.y+r.height*.65]}"); p.mouse.click(*q); p.wait_for_timeout(200); p.evaluate("S.calOn=false"); z = p.evaluate(C); check('a press on a place takes them away', z <= off + 12, (off, z)); p.evaluate("S.scanning=false"); p.evaluate(C); p.evaluate("S.scanning=true"); check('the next start brings them back', p.evaluate(C) > off + 25); p.evaluate("S.scanning=false;S.scanIdx=S.readings.length;window._fvSelIdx=20"); check('none in a result, also with a chosen reading', p.evaluate(C) <= off + 12, p.evaluate(C))
    check('no page error', not err, err); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
