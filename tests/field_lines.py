"""Paths of the current and of the voltage (FIELD): in uniform ground the lines are the known circles, a hollow pushes the current away and metal draws it; the realistic ground draws them in red and blue."""
from playwright.sync_api import sync_playwright
import os, sys
URL = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')); bad = []
def ok(c, *a): print('ok ' if c else 'BAD', *a); c or bad.append(a)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); p = b.new_page(viewport=dict(width=1536, height=730)); p.on('pageerror', lambda e: bad.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto(URL)
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); p.evaluate("applySplashPreset('void');enterApp('new_gps');HELP.set({on:false})")
    R = p.evaluate("""()=>{const o={},V=FIELD.make(()=>100,16),L=FIELD.lines(V,16,5,12,7,9,6),A=4,B=11;
      // potential of two points: V = rho/2pi (1/rA - 1/rB); along a line of current 1 - cosA + 1 - cosB' stays the same (Stokes function of two sources)
      const st=([x,z])=>(x-A)/Math.hypot(x-A,z)-(x-B)/Math.hypot(x-B,z); o.cur=Math.max(...L.cur.map(P=>{const q=P.filter(t=>Math.hypot(t[0]-A,t[1])>.5&&Math.hypot(t[0]-B,t[1])>.5).map(st);return Math.max(...q)-Math.min(...q)}));
      o.back=L.cur.filter(P=>{const e=P[P.length-1];return Math.hypot(e[0]-B,e[1])<.3}).length; const u=([x,z])=>1/Math.hypot(x-A,z)-1/Math.hypot(x-B,z),r=P=>{const v=P.filter(t=>t[1]<8).map(u);return (Math.max(...v)-Math.min(...v))/Math.abs(u([6,0]))}; o.eqM=r(L.m);
      const pole=FIELD.lines(V,16,5,0,9,0,6); o.ray=Math.max(...pole.cur.map(P=>{const t=P.filter(q=>Math.hypot(q[0]-A,q[1])>.4&&Math.hypot(q[0]-A,q[1])<9).map(q=>Math.atan2(q[1],q[0]-A));return Math.max(...t)-Math.min(...t)})); o.ring=(()=>{const t=pole.m.filter(q=>q[1]<3.9).map(q=>Math.hypot(q[0]-A,q[1]));return Math.max(...t)-Math.min(...t)})();
      const body=v=>{const W=FIELD.make((x,z)=>Math.hypot(x-7.5,z-2.2)<1.2?v:100,16),K=FIELD.lines(W,16,5,12,7,9,6,41);let n=0;K.cur.forEach(P=>{if(P.some(q=>Math.hypot(q[0]-7.5,q[1]-2.2)<.9))n++});return n}; o.hollow=body(1e4);o.same=body(100);o.metal=body(1);
      const t=performance.now();FIELD.make(()=>100,16);o.t16=performance.now()-t;const t2=performance.now();FIELD.make(()=>100,128);FIELD.make(()=>90,128);o.t128=(performance.now()-t2)/2;return o}""")
    print(R); ok(R['cur'] < .06, 'current lines in uniform ground'); ok(R['back'] >= 5, 'return to B'); ok(R['eqM'] < .04, 'equal potential through M'); ok(R['ray'] < .03 and R['ring'] < .12, 'one source: rays and rings'); ok(R['hollow'] < R['same'] < R['metal'], 'a hollow pushes the current away, metal draws it'); ok(R['t128'] < 4000, 'time')
    for arr in ('dipole', 'pole_dipole', 'pole_pole', 'schlum'):
        p.evaluate("a=>{S.scanIdx=0;document.getElementById('selArray').value=a;rebuildSurvey(false);S.scanIdx=S.readings.length;setScreen('ground')}", arr)
        p.wait_for_timeout(300); q = p.evaluate("""A0=>{const r=S.readings[S.readings.length*.7|0],L=FIELD.now(r);return [S.arr===A0&&S.readings.length,r.a,r.b,r.m,r.n,L.cur.length,L.cur.every(P=>P.length>5&&P.every(t=>isFinite(t[0]+t[1]))),!!L.m,!!L.n,Math.round(FIELD.cost())]}""", arr); print(arr, q); ok(q[0] and q[6] and q[7] and q[8] == (q[4] > 0), arr)
    b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
