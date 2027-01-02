"""The bubble of a drawing (value, kind, place) on the map, its block and the realistic ground, on electrodes, remote electrode, targets and bars; and the button that levels a turned shape."""
import os, re, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
def ok(name, good, info=''):
    print(('ok   ' if good else 'FAIL ') + name, '' if good else str(info)[:300])
    if not good: bad.append(name)
TXT = "document.getElementById('drawBubble')?.classList.contains('show')?document.getElementById('drawBubble').innerText:''"
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    p.goto('file://' + ROOT + '/index.html'); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000)
    p.evaluate("()=>{applySplashPreset('gold');enterApp('new_gps');HELP.set({delay:.2});document.getElementById('selArray').value='pole_dipole';rebuildSurvey();S.scanIdx=S.readings.length;setScreen('map');setMiniHeightPct(20)}"); p.wait_for_timeout(1000)
    if not p.evaluate("MAP_OFF"):
        p.evaluate("()=>{const a=S.electrodes[0],z=S.electrodes.at(-1);map.jumpTo({bearing:S.azDeg-90,center:[(a.lon+z.lon)/2,(a.lat+z.lat)/2],zoom:19.2});drawGeoDepthOverlay()}"); p.wait_for_timeout(1200)
        def at(js):
            x, y = p.evaluate("js=>{const r=map.getCanvas().getBoundingClientRect(),q=eval(js);return [r.left+q.x,r.top+q.y]}", js); p.mouse.move(x - 3, y); p.mouse.move(x, y); p.wait_for_timeout(500); return p.evaluate(TXT)
        rho = p.evaluate("rhoTx(shownRho(.6,.45),1)"); t = at("drawGeoDepthOverlay.place(.6,.45)"); v = float(re.search(r'[\d.]+', t or '0')[0]); ok('section on the map: value, kind and place', abs(v - float(rho)) < .05 * float(rho) and 'النوع' in t and 'X:' in t and 'Z:' in t, (t, rho))
        ok('the help bubble stays away from it', not p.evaluate("document.getElementById('helpBubble')?.classList.contains('show')"))
        t = at("(()=>{const q=map.project([S.electrodes[4].lon,S.electrodes[4].lat]),l=drawGeoDepthOverlay.lift?.(4)||[0,0];return {x:q.x+l[0],y:q.y+l[1]}})()"); ok('electrode on the map', 'القطب' in t and '5' in t and 'مقاومة التلامس' in t, t)
        p.evaluate("map.jumpTo({pitch:60,zoom:19});setUndergroundStyle('3d')"); p.wait_for_timeout(1200); t = at("drawGeoDepthOverlay.place(.6,.5)"); ok('block on the map', 'النوع' in t and 'Z:' in t, t)
        p.evaluate("map.jumpTo({pitch:0})"); p.evaluate("REMOTE.onMap()"); p.wait_for_timeout(1500); t = at("(()=>{const q=REMOTE.where(REMOTE.list()[0]);return map.project([q.lon,q.lat])})()"); ok('remote electrode on the map', '255' in t and '%' in t, t)
    p.evaluate("S.fullBlock=true;setScreen('ground');GROUND.enter()"); p.wait_for_function("GROUND.state().G?.dots?.els?.length>5", timeout=60000); p.wait_for_timeout(1500)
    def gr(js):
        x, y = p.evaluate("js=>{const r=document.getElementById('gwView').getBoundingClientRect(),G=GROUND.state().G,q=eval(js);return [r.left+q[0]*r.width/G.W,r.top+q[1]*r.height/G.H]}", js); p.mouse.move(x - 2, y); p.mouse.move(x, y); p.wait_for_timeout(300); return p.evaluate(TXT)
    FR = "(p=>[p.x,p.y])(G.proj([%s,G.front>0?G.k.lo[1]:G.k.hi[1],%s]))"
    t = gr(FR % ('.15', '.5')); ok('ground: value, kind, and the soil that is drawn', all(w in t for w in ('المقاومة', 'النوع', 'التربة المعروضة', 'X:', 'Z:', 'Y:')), t)
    t = gr(FR % ('.6', '.56')); ok('ground: a body by the material chosen for it', 'الجسم المعروض' in t, t)
    t = gr("G.dots.els[5]"); ok('ground: electrode', 'القطب' in t and '6' in t, t); t = gr("G.dots.tg[0]"); ok('ground: target', 'هدف' in t and 'العمق' in t, t); t = gr("G.dots.far[0]"); ok('ground: remote electrode', '255' in t, t)
    p.mouse.move(5, 5); p.wait_for_timeout(300); ok('it goes away with the pointer', p.evaluate(TXT) == '')
    # level
    p.evaluate("GROUND.turn(1,.8)"); p.click('#gwLevel'); a = p.evaluate("[GROUND.state().ry,GROUND.state().rx]"); p.click('#gwLevel'); c = p.evaluate("[GROUND.state().ry,GROUND.state().rx]"); ok('ground: level from the front, then from the corner', a == [0, .12] and c == [-.42, .36], (a, c))
    p.evaluate("setMiniMode('3d',true);S.rotY=1.1;S.rotX=.9"); p.click('#ms-level'); a = p.evaluate("[S.rotY,S.rotX]"); p.click('#ms-level'); ok('block: the same', a == [0, .12] and p.evaluate("S.rotY") == -.62, a)
    for m in ('ct3', 'mr3', 'xr3'): p.evaluate("m=>{setMiniMode(m,true);CT.turnTo(1,1);levelShape('mini')}", m); ok(m + ': level', p.evaluate("CT.turn()") == [0, .12])
    p.evaluate("setMiniMode('2d',true)"); a = p.evaluate("[S.rotY,S.rotX]"); p.click('#ms-level'); ok('a section stays as it is', p.evaluate("[S.rotY,S.rotX]") == a)
    p.evaluate("openModal('tomo');setTomoMode('3d');S.rotY=1"); p.click('#tm-level'); ok('studio', p.evaluate("S.rotY") == 0); p.evaluate("closeModal(true)")
    # black screen, in English
    p.evaluate("setLanguage('en');setScreen('black')"); p.wait_for_timeout(1200)
    for i, n in (('fvRead', 'bar of a reading'), ('fvElec', 'electrode')):
        r = p.locator('#' + i).bounding_box(); p.mouse.move(r['x'] + r['width'] * .5, r['y'] + r['height'] * .5); p.wait_for_timeout(300); t = p.evaluate(TXT); ok('black screen: ' + n + ', one language', len(t) > 10 and not re.search('[\u0600-\u06ff]', t), t)
    ok('no page errors', not err, err[:2]); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
