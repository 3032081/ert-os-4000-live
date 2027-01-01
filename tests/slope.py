"""Survey on a slope: the terrain effect against exact cases, the places of the stakes, the correction, the files and the page."""
import math, pathlib, sys
from playwright.sync_api import sync_playwright
URL = 'file://' + str(pathlib.Path(__file__).resolve().parent.parent / 'index.html'); bad = []
def ok(name, c, extra=''):
    print('ok  ' if c else 'FAIL', name, '' if c else extra)
    if not c: bad.append(name)
EXACT = """(()=>{const M=SLOPE_MAKE(),q=Math.SQRT1_2,h=x=>-Math.min(Math.abs(x),300),E=[];for(let i=-8;i<8;i++)E.push([(i+.5)*q,0]);const P=i=>[E[i-1][0],h(E[i-1][0])],K=v=>{const g=(a,b)=>1/Math.abs(a-b);return 2*Math.PI/(g(v[0],v[2])-g(v[1],v[2])-g(v[0],v[3])+g(v[1],v[3]))},Q=[[8,7,9,10],[7,6,10,11],[1,16,6,11],[1,10,4,7],[2,1,4,5]];
 const im=(a,b)=>{const p=P(a),r=P(b);return [p,[-p[1],-p[0]],[p[1],p[0]],[-p[0],-p[1]]].reduce((t,v)=>t+1/Math.hypot(v[0]-r[0],v[1]-r[1]),0)/4/Math.PI};
 const T=M.effect(h,E,Q,1,K);return Q.map((v,i)=>[T[i],(im(v[0],v[2])-im(v[1],v[2])-im(v[0],v[3])+im(v[1],v[3]))*K(v)])})()"""
EDGE = """(()=>{const M=SLOPE_MAKE(),Q=[[1,4,2,3],[1,10,4,7]],K=v=>{const g=(a,b)=>1/Math.abs(a-b);return 2*Math.PI/(g(v[0],v[2])-g(v[1],v[2])-g(v[0],v[3])+g(v[1],v[3]))};return [[30,0],[45,.2],[60,.2]].map(([a,X])=>{const t=Math.tan(a*Math.PI/180),h=a===30?x=>x*t:x=>x<X?0:-Math.min(400,x-X)*t;return [a,M.effect(h,Array.from({length:12},(_,i)=>[0,i]),Q,1,K)]})})()"""
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto(URL); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000)
    p.evaluate("applySplashPreset('gold');enterApp('new_gps');HELP.set({on:false});S.scanIdx=S.readings.length")
    r = p.evaluate(EXACT); ok('a ridge with a right angle: within 5% of the exact images', all(abs(a / e - 1) < .05 for a, e in r), r)
    r = p.evaluate(EDGE); ok('one even slope changes nothing', all(abs(v - 1) < .003 for v in r[0][1]), r[0]); ok('at the edge of a slope: 180 / (180 - angle)', all(abs(v / (180 / (180 - a)) - 1) < .05 for a, L in r[1:] for v in L[1:]), r[1:])
    R0 = p.evaluate("JSON.stringify(S.readings.map(r=>[r.rho,r.v]))"); E0 = p.evaluate("S.electrodes.map(e=>[e.lat,e.lon])")
    def on(js): p.evaluate("()=>{Object.assign(S.topo,%s);TOPO.set('on',1)}" % js); p.wait_for_function("TOPO.stats()", timeout=60000); return p.evaluate("TOPO.stats()")
    s = on("{src:'ang',ang:20}"); ok('20 degrees, even: no correction', abs(s['min'] - 1) < .005 and abs(s['max'] - 1) < .005, s)
    d = p.evaluate("(()=>{const e=S.electrodes,n=e.length-1;return [distanceLL(e[0],e[n]),(S.count-1)*spM()]})()"); ok('the stakes stand nearer on the map: cos 20', abs(d[0] / d[1] - math.cos(math.radians(20))) < .003, d)
    s = on("{src:'edge',high:10}"); ok('foot of the slope lower, top higher', s['min'] < .8 and s['max'] > 1.2, s); i = p.evaluate("S.readings.findIndex(r=>Math.abs(TOPO.T(r)-1)>.2)")
    a = p.evaluate("i=>{const r=S.readings[i];return [r.rho,r.k*r.v/r.i/TOPO.T(r)]}", i); ok('corrected: K V / I / T', abs(a[0] / a[1] - 1) < .02, a); ok('the corrected value is the true one', [x[0] for x in __import__('json').loads(R0)] == p.evaluate("S.readings.map(r=>r.rho)"))
    p.evaluate("TOPO.set('corr',0)"); c = p.evaluate("i=>{const r=S.readings[i];return [r.rho,TOPO.T(r)]}", i); ok('not corrected: what flat laws would give', abs(c[0] / a[0] / c[1] - 1) < .01, c)
    t = p.evaluate("_buildRes2dinvDat('x').split('\\r\\n')"); k = t.index('Topography in separate list') if 'Topography in separate list' in t else -1; n = p.evaluate('S.count'); ok('RES2DINV: heights after the readings', k > 0 and t[k + 1] == '2' and t[k + 2] == str(n) and t[k + 3 + n] == '1' and len(t[k + 3].split()) == 2, t[-12:])
    z = p.evaluate("S.scanIdx===S.readings.length"); ok('the finished survey stays finished', z); p.evaluate("saveLastSession()"); ok('kept in the session', p.evaluate("getLastSession().topo.src") == 'edge')
    p.evaluate("TOPO.set('corr',1)"); p.evaluate("openModal('ai_report')"); p.wait_for_timeout(5000); q = p.evaluate("(()=>{const e=[...document.querySelectorAll('.rep-page')].find(x=>x.querySelector('.rep-page-h').textContent.includes('مسح على منحدر: الارتفاعات'));return e?[!!e.querySelector('.rep-sim'),e.querySelectorAll('tbody tr').length,e.innerText.includes('مصححة')]:0})()"); ok('a page in the report', q and q[0] and q[1] == math.ceil(n / 2) and q[2], q); p.evaluate('closeModal(true)')
    d = p.evaluate("i=>{const r=S.readings[i];r.src='T';r.rho=100;TOPO.apply();const a=[r.rho,TOPO.T(r),devState()[0].find(q=>q[0]===quadKey(r))[1]];TOPO.apply();a.push(r.rho);delete r.src;r.b0=null;return a}", i); ok('a device reading is corrected once, and saved as measured', abs(d[0] * d[1] - 100) < .6 and d[2] == 100 and d[3] == d[0], d); p.evaluate("rebuildSurvey();S.scanIdx=S.readings.length"); p.wait_for_timeout(1500)
    p.evaluate("TOPO.set('on',0)"); p.wait_for_timeout(300); ok('off: everything as before', p.evaluate("JSON.stringify(S.readings.map(r=>r.rho))") == p.evaluate("a=>JSON.stringify(JSON.parse(a).map(r=>r[0]))", R0) and p.evaluate("S.electrodes.map(e=>[e.lat,e.lon])") == E0)
    # heights from the map (its tiles are replaced by a known hill)
    p.evaluate("()=>{const o=S.electrodes[0];TOPO._height((la,lo)=>200+distanceLL({lat:la,lon:lo},o)*Math.tan(12*Math.PI/180))}"); p.evaluate("TOPO.useMap()"); p.wait_for_function("TOPO.stats()", timeout=60000); m = p.evaluate("[S.topo.on,S.topo.src,TOPO.profile().mean,TOPO.profile().z[0]]"); ok('from the map: 12 degrees, 200 m above the sea', m[0] == 1 and m[1] == 'map' and abs(m[2] - 12) < .2 and abs(m[3] - 200) < .1, m)
    p.evaluate("()=>{const o=S.electrodes[0],q=S.electrodes.at(-1);TOPO._height((la,lo)=>{const k=Math.cos(o.lat*Math.PI/180),ax=(q.lon-o.lon)*k,ay=q.lat-o.lat,l=Math.hypot(ax,ay),x=(lo-o.lon)*k,y=la-o.lat;return 90+(x*ay-y*ax)/l*111195*Math.tan(.35)})}"); p.evaluate("TOPO.useMap()"); p.wait_for_function("TOPO.stats()", timeout=60000); ok('a line across a slope is noticed', p.evaluate("S.topo.dir") == 'along' and abs(p.evaluate("S.topo.ang") - 20) < 1, p.evaluate("[S.topo.dir,S.topo.ang]"))
    p.evaluate("TOPO._height(null);S.topo.on=0;window._topoTest=1;const o=S.electrodes[0];TOPO._height((la,lo)=>50+distanceLL({lat:la,lon:lo},o)*.4);TOPO.watch()"); p.wait_for_timeout(3600); ok('the program notices a slope by itself', 'انحدار' in p.inner_text('#guardNote'), p.inner_text('#guardNote'))
    for l in ('en', 'es', 'ja', 'ar'):
        p.evaluate("l=>{setLanguage(l);openSettings('topo')}", l); p.wait_for_timeout(500); x = p.inner_text('#modalBody'); w = p.evaluate("modalBody.scrollWidth-modalBody.clientWidth"); ok(l + ': one language, inside the window', any('\u0600' <= c <= '\u06ff' for c in x) == (l == 'ar') and w <= 1, (x[:200], w))
    ok('no page errors', not err, err[:3]); b.close()
print('failed:', bad or 'none'); sys.exit(1 if bad else 0)
