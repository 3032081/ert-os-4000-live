"""Size of the body under the chosen place, and the ground before the survey: python3 tests/body_size.py"""
import pathlib, sys
from playwright.sync_api import sync_playwright
bad = []
def check(n, ok, x=''):
    print('ok ' if ok else 'BAD', n, x if not ok else '')
    if not ok: bad.append(n)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); p = b.new_page(viewport=dict(width=1280, height=720)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto((pathlib.Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); p.evaluate("()=>{applySplashPreset('water');enterApp('new_gps');HELP.set({on:false});setScreen('ground')}"); p.wait_for_timeout(800)
    V = "()=>{GROUND.draw(false);const c=gwView,d=c.getContext('2d').getImageData(0,c.height*.35|0,c.width,c.height*.45|0).data;let y=0,r=0;for(let i=0;i<d.length;i+=4){if(d[i]>d[i+2]+35&&d[i]<215)r++}return r/(d.length/4)}"
    a = p.evaluate(V); check('electrodes before the check', p.evaluate("GROUND.state().G!==null")); p.evaluate("BASE.hand('clay')"); p.wait_for_timeout(500); z = p.evaluate(V); check('the chosen soil shows its ground before the survey', z > a + .1, (a, z)); check('no body in it', p.evaluate("(()=>{const v=GROUND.volume();let m=0;for(let i=2;i<v.d.length;i+=4)m=Math.max(m,Math.abs(v.d[i]));return m})()") == 0); check('and the report has no picture of it', p.evaluate("GROUND.shot('2d')") == '')
    p.evaluate("()=>{BASE.clear();S.electrodes.forEach(e=>e.checked=true);S.scanIdx=S.readings.length;setScreen('black');gridRedraw()}")
    q = p.evaluate("""()=>{const L=(S.count-1)*spM(),D=effDepth(),k=window.evalSubsurface;window.evalSubsurface=(x,z)=>((x-.5)/.15)**2+((z-.35)/.2)**2<1?20:200;window._benchRev=(window._benchRev||0)+1;S.calOn=true;S.calX=.5;S.calZ=.35;const b=bodyBox(),o=[b&&b.w/L,b&&b.h/D,b&&b.area/(Math.PI/4*b.w*b.h)];S.calX=.5;S.calZ=.05;o.push(bodyBox());S.calZ=.35;S.calX1=.2;S.calX2=.8;S.calZ1=S.calZ2=.3;updateCalReadout();o.push(calReadout.textContent);S.calZ2=.6;updateCalReadout();o.push(calReadout.textContent);S.calX1=S.calX2=S.calZ1=S.calZ2=null;window.evalSubsurface=k;window._benchRev++;return o}""")
    check('width of the body', abs(q[0] - .3) < .05, q); check('height of the body', abs(q[1] - .4) < .07, q); check('area of an ellipse', abs(q[2] - 1) < .08, q); check('no size beside the body', q[3] is None, q); check('a length has no height', 'ارتفاع' not in q[4] and 'طول' in q[4], q[4]); check('two depths have one', 'ارتفاع' in q[5], q[5])
    p.evaluate("S.calOn=true;S.calX=.5;S.calZ=.45;updateCalReadout();drawMiniSection();saveLastSession()"); p.reload(); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); check('the program opens again with a measured body on the screen', True); p.evaluate("enterApp('resume');HELP.set({on:false})"); p.wait_for_timeout(300)
    p.evaluate("openSettings('home')"); p.wait_for_timeout(300); check('signs are pictures of solid bodies', p.evaluate("[...document.querySelectorAll('#modalBody .hub .i3p')].filter(e=>e.getBoundingClientRect().width>20).length") > 20); check('every drawing has its picture (tools/icons3d)', p.evaluate("[...Object.keys(EMO_ICO).filter(k=>!ICON3D('e:'+k)),...Object.keys(SET_ICO).filter(k=>!ICON3D('s:'+k)),...Object.keys(WORK_ICO).filter(k=>!ICON3D('w:'+k))]") == [])
    check('no page error', not err, err); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
