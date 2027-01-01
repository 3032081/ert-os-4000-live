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
    for _ in range(8): p.locator('#ms-mode-tog').click(); seen.append(p.evaluate("S.miniMode"))
    ok('one button: 2D, 3D, CT, 3D CT, MR, 3D MR, X-ray, 3D X-ray and back', seen == ['2d', '3d', 'ct', 'ct3', 'mr', 'mr3', 'xr', 'xr3', '2d'], seen); p.evaluate("setMiniMode('ct',true)"); p.wait_for_timeout(200)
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
    gx, gy = bx['x'] + bx['width'] - 60, bx['y'] + 20; p.mouse.move(gx, gy); p.mouse.down(); p.mouse.move(gx - 60, gy + 12, steps=4); p.mouse.up(); p.wait_for_timeout(120); ok('a drag turns it, and not the coloured block', p.evaluate("CT.turn()") != t0 and p.evaluate("[S.rotX,S.rotY]") == own)
    q = p.evaluate("(()=>{const q=miniSecCanvas._ct3[0],u=(q.u0+q.u1)/2,v=(q.v0+q.v1)/2;return {k:q.kind,u,v,x:q.A.x+u*(q.U.x-q.A.x)+v*(q.D.x-q.A.x),y:q.A.y+u*(q.U.y-q.A.y)+v*(q.D.y-q.A.y)}})()"); p.mouse.click(bx['x'] + q['x'], bx['y'] + q['y']); r = p.evaluate("[S.calX,S.ctY,S.calZ]"); w = {'xz': (r[0], r[2]), 'yz': (r[1], r[2]), 'xy': (r[0], r[1])}[q['k']]; ok('a press on a cut puts the point there', abs(w[0] - q['u']) < .03 and abs(w[1] - q['v']) < .03, [q, r])
    for k, get in (('x', 'S.calX'), ('y', 'S.ctY'), ('z', 'S.calZ')):
        p.evaluate("S.calX=.5;S.ctY=.5;S.calZ=.5;S.calOn=true;drawMiniSection()"); t0 = p.evaluate("CT.turn()"); f = p.evaluate("k=>{const f=miniSecCanvas._ct3f.find(q=>q.k===k);return [f.kn.x,f.kn.y,...f.ax]}", k); p.mouse.move(bx['x'] + f[0], bx['y'] + f[1]); p.mouse.down(); p.mouse.move(bx['x'] + f[0] + f[2] * .2, bx['y'] + f[1] + f[3] * .2, steps=6); p.mouse.up(); v = p.evaluate("[S.calX,S.ctY,S.calZ]"); i = 'xyz'.index(k)
        ok(f'line {k} moves with the mouse, the others stay', .6 < v[i] < .78 and all(abs(v[j] - .5) < 1e-6 for j in range(3) if j != i) and p.evaluate("CT.turn()") == t0, v)
    inkf = "(()=>{const d=miniSecCanvas.getContext('2d').getImageData(0,0,miniSecCanvas.width,miniSecCanvas.height).data;let c=0,l=0;for(let i=0;i<d.length;i+=16){const a=Math.max(d[i],d[i+1],d[i+2]),b=Math.min(d[i],d[i+1],d[i+2]);if(a>60)l++;if(a-b>90)c++}return [c,l]})()"
    for m in ('ct', 'ct3'):
        p.evaluate("m=>{S.calOn=false;CT.tone(false);_setVolSlice('all',1);setMiniMode(m,true)}", m); g = p.evaluate(inkf); p.evaluate("cycleColorPalette()"); ok(m + ': choosing colours colours it', p.evaluate("S.ctCol") and p.evaluate(inkf)[0] > g[0] * 2 + 200, [g, p.evaluate(inkf)])
        p.evaluate("CT.tone(false)"); ok(m + ': and back to grey', abs(p.evaluate(inkf)[0] - g[0]) < 60, [g, p.evaluate(inkf)]); p.evaluate("_setVolSlice('x',.5);_setVolSlice('z',.6)"); ok(m + ': the cut takes a part away', p.evaluate(inkf)[1] < g[1] * .85 if m == 'ct' else p.evaluate("Math.max(...miniSecCanvas._ct3.filter(q=>q.kind==='xz').map(q=>q.u1))<=.5&&Math.min(...miniSecCanvas._ct3.filter(q=>q.kind==='xz').map(q=>q.v0))>.39"), [g, p.evaluate(inkf)]); p.evaluate("_setVolSlice('all',1);S.calOn=true;drawMiniSection()")
        ok(m + ': the cut and colour panels of the studio are there', p.evaluate("(()=>{openModal('tomo');const r=['tmCutPanel','tmColorPanel'].every(i=>document.getElementById(i).offsetWidth>0)&&document.querySelector('#tmColorPanel .ct-tone').offsetWidth>0;closeModal(true);return r})()"))
        q = p.evaluate("m=>m==='ct'?(q=>[q.x+q.w*.3,q.y+q.h*.3])(miniSecCanvas._ct[0]):(q=>{const u=(q.u0+q.u1)/2,v=(q.v0+q.v1)/2;return [q.A.x+u*(q.U.x-q.A.x)+v*(q.D.x-q.A.x),q.A.y+u*(q.U.y-q.A.y)+v*(q.D.y-q.A.y)]})(miniSecCanvas._ct3[0])", m); p.mouse.move(bx['x'] + q[0] + 2, bx['y'] + q[1]); p.mouse.move(bx['x'] + q[0], bx['y'] + q[1]); p.wait_for_timeout(120); h = p.evaluate("miniSecCanvas._ctHov"); ok(m + ': the floating bubble follows the mouse', bool(h) and 0 <= h['x'] <= 1 and 0 <= h['z'] <= 1, h); p.mouse.move(600, 20); p.wait_for_timeout(120); ok(m + ': and goes away with it', p.evaluate("!miniSecCanvas._ctHov"))
    q = p.evaluate("(()=>{const q=miniSecCanvas._ct3[0],u=(q.u0+q.u1)/2,v=(q.v0+q.v1)/2;return [q.A.x+u*(q.U.x-q.A.x)+v*(q.D.x-q.A.x),q.A.y+u*(q.U.y-q.A.y)+v*(q.D.y-q.A.y)]})()"); p.mouse.move(bx['x'] + q[0], bx['y'] + q[1])
    z = p.evaluate("S.calZ"); p.mouse.wheel(0, -300); p.wait_for_timeout(120); ok('the wheel changes the depth', p.evaluate("S.calZ") < z)
    p.evaluate("S.scanIdx=0;drawMiniSection();S.scanIdx=4;drawMiniSection();S.scanIdx=S.readings.length;drawMiniSection();setMiniMode('ct',true)")
    # MR look: the same cuts with the greys turned round; the values stay, and the picture says that it is only a look
    lum = "(()=>{const q=miniSecCanvas._ct[0],k=miniSecCanvas.width/SCR.rect(miniSecCanvas).width,g=miniSecCanvas.getContext('2d'),at=(x,z)=>g.getImageData((q.x+q.w*x)*k,(q.y+q.h*z)*k,1,1).data[0];return [at(.64,.44),at(.36,.36)]})()"
    p.evaluate("_setVolSlice('all',1);S.calOn=false;S.ctY=.5;S.isoOnly=false;CT.tone(false);setMiniMode('ct',true)"); a0 = p.evaluate(lum); v0 = p.evaluate("CT.val(.64,.5,.44)"); p.evaluate("setMiniMode('mr',true)"); a1 = p.evaluate(lum); ok('MR: light = lower resistivity, CT the other way', a0[0] > a0[1] and a1[1] > a1[0] + 60, (a0, a1)); ok('MR changes no value', p.evaluate("CT.val(.64,.5,.44)") == v0)
    said = p.evaluate("(()=>{const C=CanvasRenderingContext2D.prototype,f=C.fillText,L=[];C.fillText=function(s){L.push(String(s))};for(const m of ['mr','mr3','ct']){L.push('#'+m);setMiniMode(m,true)}C.fillText=f;return L.join('|')})()"); ok('MR says that resistivity is what is measured', said.count('شكل رنين فقط') >= 2 and 'شكل رنين' not in said.split('#ct')[1], said[:200])
    p.evaluate("setMiniMode('mr3',true)"); ok('MR in space: three cuts, and a place to come back to', p.evaluate("new Set(miniSecCanvas._ct3.map(q=>q.kind)).size===3&&(saveLastSession(),Object.values(localStorage).some(v=>v.includes('\"miniMode\":\"mr3\"')))"))
    # X-ray look: the whole ground added up, so the place of the cut does not change the picture
    p.evaluate("S.calOn=false;S.ctY=.5;setMiniMode('xr',true)"); film = "(()=>{const q=miniSecCanvas._ct[0],k=miniSecCanvas.width/SCR.rect(miniSecCanvas).width;return miniSecCanvas.getContext('2d').getImageData((q.x+q.w*.3)*k,(q.y+q.h*.3)*k,(q.w*.5)*k,20).data.join()})()"; a0 = p.evaluate(film); x0 = p.evaluate(lum); p.evaluate("S.ctY=.05;drawMiniSection()"); ok('X-ray: one film for the whole depth of view', p.evaluate(film) == a0); ok('X-ray: light = higher resistivity', x0[0] > x0[1] + 40, x0); p.evaluate("S.ctY=.5;setMiniMode('xr3',true)"); ok('X-ray in space', p.evaluate("new Set(miniSecCanvas._ct3.map(q=>q.kind)).size") == 3)
    # no curtain: with the bodies isolated a cut is glass wherever there is no body
    p.evaluate("_setVolSlice('all',1);S.calOn=false;S.calX=.2;S.calZ=.95;S.ctY=.02;S.isoOnly=true;setMiniMode('ct3',true)"); dark = p.evaluate("(()=>{let a=0,n=0;for(const q of miniSecCanvas._ct3){const cv=q.img;const d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;for(let i=0;i<d.length;i+=4){n++;if(d[i+3]>0&&Math.max(d[i],d[i+1],d[i+2])<60)a++}}return a/n})()"); ok('isolated: no dark curtain over the body', dark < .01, dark); p.evaluate("S.isoOnly=false;S.calOn=true;S.ctY=.5;drawMiniSection()")
    full = "document.querySelector('#modalBg .modal').classList.contains('modal-full')"
    for _ in range(2):
        p.locator('.ms-row [data-i18n=fullScr]').click(); f = p.evaluate(full); p.evaluate("closeModal(true)"); p.locator('#btnTomoTop').click(); ok('full screen and 2D / 3D open the studio in two sizes', f and not p.evaluate(full) and p.evaluate("S.openModalId") == 'tomo'); p.evaluate("closeModal(true)")
    p.evaluate("setMiniMode('ct3',true)"); ok('metres along the cuts in space', p.evaluate("(miniSecCanvas._rulers||[]).length") >= 2, p.evaluate("miniSecCanvas._rulers")); p.evaluate("setMiniMode('ct',true)")
    p.evaluate("saveLastSession&&saveLastSession(true)"); p.reload(); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate("enterApp('resume')"); p.wait_for_timeout(700); ok('the view comes back after closing', p.evaluate("S.miniMode") == 'ct', p.evaluate("S.miniMode"))
    for l in ('en', 'de', 'ja'): p.evaluate(f"setLanguage('{l}')"); p.wait_for_timeout(250); t = p.evaluate("document.getElementById('ms-mode-tog').textContent"); ok(l + ': the button is not Arabic', not any('\u0600' <= x <= '\u06ff' for x in t), t)
    ok('no page errors', not err, err); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
