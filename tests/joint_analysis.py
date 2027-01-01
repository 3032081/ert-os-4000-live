"""FUSE: every method on the same readings. Known made-up grounds: a body that is there is found, none is drawn where there is none, and nothing of the AI report follows the colours or the view of the screen."""
import pathlib, sys
from playwright.sync_api import sync_playwright
URL = 'file://' + str(pathlib.Path(__file__).resolve().parent.parent / 'index.html'); bad = []
def ok(name, c, extra=''):
    print('ok  ' if c else 'FAIL', name, '' if c else str(extra)[:500])
    if not c: bad.append(name)
# values put into the readings and into the section by hand: f(x, z) in parts of the line and of the depth
SETV = """f=>{const g=new Function('x','z','return '+f),L=(S.count-1)*spM(),D=effDepth();window.evalSubsurface=(x,z)=>g(x,z);S.readings=S.readings.map(d=>({...d,rho:+g(d.x/L,d.z/D).toFixed(1)}));S.scanIdx=S.readings.length;const F=FUSE.now();let n=0,w=0;for(let j=0;j<FUSE.NZ;j++)for(let i=0;i<FUSE.NX;i++){const v=F.sc[j*FUSE.NX+i];if(Math.abs(v)>=.5)n++;}return {n,use:F.use,at:(a=>a.map(q=>+F.at(q[0],q[1]).toFixed(2)))([[.62,.45],[.35,.35],[.5,.15]])}}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto(URL)
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); p.evaluate("applySplashPreset('gold');enterApp('new_gps');HELP.set({on:false});S.scanIdx=S.readings.length"); p.wait_for_timeout(500)
    v = p.evaluate("runAiInterpretation().anomalies.map(a=>[a.conf,FUSE.vote(a)])"); ok('targets have the share of the methods, not a made-up figure', v and all(q[0] == q[1]['pct'] for q in v), v); ok('the bodies of the gold ground are seen by most methods', all(q[1]['drawn'] for q in v), v)
    # view and colours of the screen
    R = "()=>{const h=buildAiReportHtml(getClientMeta(),runAiInterpretation());let n=7;for(let i=0;i<h.length;i++)n=n*31+h.charCodeAt(i)|0;return [h.replace(/\\d\\d:\\d\\d:\\d\\d/g,'').length,ANA.lock(()=>repSectionImg([])),ANA.lock(()=>capture3dVolumeImg()),ANA.real().toDataURL('image/jpeg',.5)]}"
    a = p.evaluate(R); p.evaluate("()=>{COLOR_UI.setPal('surfer');S.colorCfg={...S.colorCfg,minRho:60,maxRho:700,count:6};S.isoOnly=true;S.rotY=1.4;S.volSliceX=.5;S.miniMode='3d'}"); keep = p.evaluate("JSON.stringify([S.colorPal,S.colorCfg,S.isoOnly,S.volSliceX])"); c = p.evaluate(R)
    for i, n in ((1, 'section'), (2, 'block'), (3, 'picture of the ground')): ok('not changed by the colours or the view: ' + n, a[i] == c[i])
    ok('the choices of the screen are still there', p.evaluate("JSON.stringify([S.colorPal,S.colorCfg,S.isoOnly,S.volSliceX])") == keep)
    ok('the AI colours: lighter = higher, blue only where it is low', p.evaluate("(()=>{const L=c=>.2126*c[0]+.7152*c[1]+.0722*c[2],N=ANA.NATURAL;return N.every((q,i)=>!i||L(q[1])>L(N[i-1][1]))})()"))
    p.evaluate("()=>{S.isoOnly=false;S.volSliceX=1;COLOR_UI.setPal('ert4k')}")
    p.evaluate("openModal('ai_report')"); p.wait_for_timeout(700)
    for l in ('ar', 'en', 'ja'):
        p.evaluate("l=>setLanguage(l)", l); p.wait_for_timeout(500); t = p.evaluate("(()=>{const P=[...document.querySelectorAll('#aiReportPreviewWrap .rep-page')],e=P.find(x=>x.querySelector('.ana-end')&&x.querySelector('.rep-fig img'));return e?[e.querySelectorAll('tbody tr').length,e.innerText]:0})()"); ok(l + ': table of the methods in the report, one language', t and t[0] >= 8 and (l == 'ar') == any('\u0600' <= k <= '\u06ff' for k in t[1]), t)
    p.evaluate("setLanguage('ar');closeModal(true)")
    q = p.evaluate(SETV, '120'); ok('even ground: nothing is drawn', q['n'] == 0, q)
    q = p.evaluate(SETV, 'z<.4?80:400'); ok('two flat layers: no body', q['n'] < 60 and abs(q['at'][0]) < .5, q)
    q = p.evaluate(SETV, 'Math.hypot((x-.62)*2.2,z-.45)<.24?900:120'); ok('a resistive body is found at its place', q['at'][0] >= .5 and abs(q['at'][1]) < .5 and abs(q['at'][2]) < .5, q)
    q = p.evaluate(SETV, 'Math.hypot((x-.62)*2.2,z-.45)<.24?25:120'); ok('so is a conductive one', q['at'][0] <= -.5 and abs(q['at'][1]) < .5, q)
    q = p.evaluate(SETV, '120*(1+.12*Math.sin(x*71+z*37))'); ok('noise of 12%: nothing is drawn', q['n'] < 20, q)
    p.evaluate("S.scanIdx=5"); ok('an unfinished survey has no joint result', p.evaluate("FUSE.now()===null"))
    ok('no page errors', not err, err[:3]); b.close()
print('failed:', bad or 'none'); sys.exit(1 if bad else 0)
