"""CT view: the third state of the 2D / 3D button, three grey cuts through one point, for one line and for a whole square."""
import os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
def ok(name, good, info=''):
    print(('ok   ' if good else 'FAIL ') + name, '' if good else info)
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e)))
    p.route('http**://**/*', lambda r: r.abort()); p.goto('file://' + ROOT + '/index.html')
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    p.evaluate("applySplashPreset('gold');enterApp('new_gps')"); p.wait_for_timeout(900); p.evaluate("S.scanIdx=S.readings.length;setMiniHeightPct(50)")
    seen = [p.evaluate("S.miniMode")]
    for _ in range(4): p.locator('#ms-mode-tog').click(); seen.append(p.evaluate("S.miniMode"))
    ok('one button: 2D, 3D, CT, 3D CT and back', seen == ['2d', '3d', 'ct', 'ct3', '2d'], seen); p.evaluate("setMiniMode('ct',true)"); p.wait_for_timeout(200)
    ok('the studio follows', p.evaluate("S.tomoMode") == 'ct'); ok('three pictures', p.evaluate("miniSecCanvas._ct.map(q=>q.kind).join()") == 'xz,yz,xy')
    ok('the pictures are grey', p.evaluate("(()=>{const q=miniSecCanvas._ct[0],k=miniSecCanvas.width/SCR.rect(miniSecCanvas).width,d=miniSecCanvas.getContext('2d').getImageData((q.x+q.w*.3)*k,(q.y+q.h*.6)*k,(q.w*.2)*k,8).data;let m=0,n=0;for(let i=0;i<d.length;i+=4){const v=Math.max(d[i],d[i+1],d[i+2])-Math.min(d[i],d[i+1],d[i+2]);if(v<12)n++;m++}return n/m})()") > .8)
    ok('the value on the line is that of the section', p.evaluate("[[.3,.4],[.64,.44],[.5,.2]].every(([x,z])=>Math.abs(CT.val(x,.5,z)-Math.log10(shownRho(x,z)))<1e-9)"))
    ok('light = higher: the vein is lighter than the conductor', p.evaluate("CT.val(.64,.5,.44)>CT.val(.36,.5,.36)"))
    c = p.locator('#miniSecCanvas'); bx = c.bounding_box(); q = p.evaluate("miniSecCanvas._ct[0]"); p.mouse.click(bx['x'] + q['x'] + q['w'] * .4, bx['y'] + q['y'] + q['h'] * .3); r = p.evaluate("[S.calX,S.calZ]"); ok('a press puts the point', abs(r[0] - .4) < .02 and abs(r[1] - .3) < .03, r)
    p.mouse.wheel(0, 300); p.wait_for_timeout(150); ok('the wheel goes to the next cut', abs(p.evaluate("S.ctY") - .525) < 1e-6, p.evaluate("S.ctY"))
    p.evaluate("S.isoOnly=true;drawMiniSection();S.isoOnly=false;S.scanIdx=0;drawMiniSection();S.scanIdx=5;drawMiniSection();S.scanIdx=S.readings.length;drawMiniSection()")
    # the cuts in space: turn, press, wheel; the coloured block keeps its own turn
    p.evaluate("setMiniMode('ct3',true)"); p.wait_for_timeout(200); own = p.evaluate("[S.rotX,S.rotY]"); t0 = p.evaluate("CT.turn()"); cx, cy = bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2
    ok('3D CT draws the three cuts', p.evaluate("new Set(miniSecCanvas._ct3.map(q=>q.kind)).size") == 3, p.evaluate("miniSecCanvas._ct3.length"))
    p.mouse.move(cx, cy); p.mouse.down(); p.mouse.move(cx + 60, cy + 12, steps=4); p.mouse.up(); p.wait_for_timeout(120); ok('a drag turns it, and not the coloured block', p.evaluate("CT.turn()") != t0 and p.evaluate("[S.rotX,S.rotY]") == own)
    q = p.evaluate("(()=>{const q=miniSecCanvas._ct3[0],u=(q.u0+q.u1)/2,v=(q.v0+q.v1)/2;return {k:q.kind,u,v,x:q.A.x+u*(q.U.x-q.A.x)+v*(q.D.x-q.A.x),y:q.A.y+u*(q.U.y-q.A.y)+v*(q.D.y-q.A.y)}})()"); p.mouse.click(bx['x'] + q['x'], bx['y'] + q['y']); r = p.evaluate("[S.calX,S.ctY,S.calZ]"); w = {'xz': (r[0], r[2]), 'yz': (r[1], r[2]), 'xy': (r[0], r[1])}[q['k']]; ok('a press on a cut puts the point there', abs(w[0] - q['u']) < .03 and abs(w[1] - q['v']) < .03, [q, r])
    z = p.evaluate("S.calZ"); p.mouse.wheel(0, -300); p.wait_for_timeout(120); ok('the wheel changes the depth', p.evaluate("S.calZ") < z)
    p.evaluate("S.scanIdx=0;drawMiniSection();S.scanIdx=4;drawMiniSection();S.scanIdx=S.readings.length;drawMiniSection();setMiniMode('ct',true)")
    p.evaluate("saveLastSession&&saveLastSession(true)"); p.reload(); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate("enterApp('resume')"); p.wait_for_timeout(700); ok('the view comes back after closing', p.evaluate("S.miniMode") == 'ct', p.evaluate("S.miniMode"))
    for l in ('en', 'de', 'ja'): p.evaluate(f"setLanguage('{l}')"); p.wait_for_timeout(250); t = p.evaluate("document.getElementById('ms-mode-tog').textContent"); ok(l + ': the button is not Arabic', not any('\u0600' <= x <= '\u06ff' for x in t), t)
    ok('no page errors', not err, err); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
