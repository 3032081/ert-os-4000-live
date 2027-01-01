"""The remote electrode of Pole-Dipole and Pole-Pole: its place, distance, sign and error, on the black screen, the map and the ground; and the heads of the small panels have the look of the grips."""
import os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
def ok(name, good, info=''):
    print(('ok   ' if good else 'FAIL ') + name, '' if good else str(info)[:400])
    if not good: bad.append(name)
SET = "a=>{document.getElementById('selArray').value=a;rebuildSurvey();S.scanIdx=S.readings.length;drawFieldSide()}"
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    def start(): p.goto('file://' + ROOT + '/index.html'); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000)
    start(); p.evaluate("applySplashPreset('gold');enterApp('new_gps');HELP.set({on:false});setScreen('black')"); p.evaluate(SET, 'dipole'); p.wait_for_timeout(600)
    ok('an array without a remote electrode draws none', p.evaluate("REMOTE.list().length===0 && document.getElementById('fvElec')._span[0]===24"))
    p.evaluate(SET, 'pole_pole'); R = p.evaluate("[REMOTE.list(), ARR_GUIDE.longAM('pole_pole')*spM(), (S.count-1)*spM()]")
    ok('Pole-Pole: B and N, on opposite sides, 20 times the longest A-M', [r['c'] for r in R[0]] == ['B', 'N'] and [r['p'] for r in R[0]] == ['ext1', 'extN'] and abs(R[0][0]['D'] - 20 * R[1]) < .01, R)
    ok('distances from electrode 1 and from the last one', abs(R[0][0]['dN'] - R[0][0]['d1'] - R[2]) < .01 and abs(R[0][1]['d1'] - R[0][1]['dN'] - R[2]) < .01, R)
    e = p.evaluate("[REMOTE.error(), REMOTE.error(REMOTE.rule()*1.5).max, REMOTE.need(5), REMOTE.error(REMOTE.need(5)).max, REMOTE.error(REMOTE.need(5)*.95).max]")
    # by hand, widest reading A1 M16: L = 15a, B at -20L, N at 21L
    L = R[2]; h = abs((1 / L - 1 / (21 * L) - 1 / (21 * L) + 1 / (41 * L)) / (1 / L) - 1) * 100
    ok('the error agrees with the calculation by hand and with the books (about 7%, 5% at 30 times)', abs(e[0]['max'] - h) < .6 and 4 < e[1] < 5.5 and e[3] <= 5 < e[4], [e, h])
    t = p.evaluate("()=>{const v=S.readings.map(r=>r.rho);REMOTE.set('B','+');const w=S.readings.map(r=>r.rho);return [v.every((x,i)=>x===w[i]),REMOTE.list().map(r=>[r.sign,r.col])]}")
    ok('positive is red, negative is blue, and no resistivity changes', t[0] and t[1] == [['+', '#ef2b2b'], ['-', '#1d6fff']], t)
    px = p.evaluate("()=>{drawFieldSide();const c=document.getElementById('fvElec'),x=c.getContext('2d'),k=c.width/c.clientWidth,d=x.getImageData(0,0,c.width,c.height).data,o={r:0,b:0};for(let i=0;i<d.length;i+=4){const X=(i/4)%c.width;if(X<70*k&&d[i]>190&&d[i+1]<80&&d[i+2]<80)o.r++;if(X>c.width-70*k&&d[i+2]>200&&d[i]<90&&d[i+1]<150)o.b++}return [o,c._span]}")
    ok('both stand on the black screen, in their colours', px[0]['r'] > 20 and px[0]['b'] > 20 and px[1][0] > 24, px)
    p.evaluate("()=>{const c=document.getElementById('fvElec'),r=c.getBoundingClientRect();c.dispatchEvent(new MouseEvent('click',{bubbles:true,clientX:r.left+20,clientY:r.top+r.height/2}))}"); p.wait_for_timeout(500)
    ok('a press on it opens its window', p.evaluate("!!document.getElementById('remotePage') && document.getElementById('remotePage').offsetWidth>200"))
    x = p.inner_text('#remotePage'); ok('the window says distance, error and the two rules', '1275' in x and '%' in x and 'موجب' in x and '20 ×' in x, x)
    p.fill('#remotePage input[type=number]', '300'); p.dispatch_event('#remotePage input[type=number]', 'change'); ok('a distance of his own, with its larger error', p.evaluate("REMOTE.dist()===300 && REMOTE.error().max>15"))
    p.evaluate("PRIV.set ? PRIV.set(true) : 0; REMOTE.show()"); ok('without the site coordinates none is shown', not __import__('re').search(r'\d\.\d{5,}', p.inner_text('#remotePage'))); p.evaluate("PRIV.set ? PRIV.set(false) : 0; closeModal(true)")
    m = p.evaluate("()=>{const q=REMOTE.list(),f=REMOTE.lines();return q.map((r,i)=>{const c=f[i].geometry.coordinates;return [r.D,distanceLL({lat:c[0][1],lon:c[0][0]},{lat:c[1][1],lon:c[1][0]})]})}"); ok('on the map it is as far as it says', all(abs(u - v) < max(.5, .005 * u) for u, v in m), m)
    p.evaluate("setScreen('map')"); p.wait_for_timeout(900); ok('pins with sign and distance on the map', p.evaluate("MAP_OFF || document.querySelectorAll('.rm-pin').length===2"))
    p.evaluate("saveLastSession()"); start(); p.evaluate("enterApp('resume_last')") if p.evaluate("typeof enterApp==='function'") else 0; p.wait_for_timeout(900)
    ok('place, distance and sign come back after closing', p.evaluate("S.remote.d===300 && S.remote.B==='+' && S.remote.N==='-'"), p.evaluate("S.remote"))
    p.evaluate("HELP.set({on:false});setLanguage('en');setScreen('ground')"); p.evaluate(SET, 'pole_dipole'); p.evaluate("REMOTE.set('d',0);GROUND.enter()"); p.wait_for_timeout(5000); q = p.evaluate("[REMOTE.list(),REMOTE.error().max]")
    ok('Pole-Dipole: B alone, at right angles, error below 5%', [r['c'] for r in q[0]] == ['B'] and q[0][0]['p'] == 'perp' and q[1] < 5, q)
    # injection and measurement are drawn on the ground for every array, also when B or N stands far away
    for a in ('pole_dipole', 'pole_pole', 'dipole'):
        p.evaluate("a=>{document.getElementById('selArray').value=a;rebuildSurvey();S.scanIdx=S.readings.length;window._fvSelIdx=-1;GROUND.touch()}", a); im = lambda: (p.wait_for_timeout(3500), p.wait_for_function("()=>{const c=document.getElementById('gwView'),d=c.width&&c.getContext('2d').getImageData(0,0,c.width,c.height).data;if(!d)return false;for(let i=3;i<d.length;i+=4000)if(d[i])return true;return false}", timeout=60000), p.wait_for_timeout(1500), p.evaluate("()=>{const c=document.getElementById('gwView'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let y=0,b=0;for(let i=0;i<d.length;i+=4){if(d[i]>215&&d[i+1]<95&&d[i+2]<95)y++;if(d[i]<110&&d[i+1]>150&&d[i+2]>215)b++}return [y,b]}"))[-1]
        u = im(); p.evaluate("window._fvSelIdx=S.readings.length>>1;GROUND.touch()"); v = im(); q = [v[0] - u[0], v[1] - u[1]]
        ok(a + ': injection and measurement on the ground', q[0] > 60 and q[1] > 10, (u, v))
    p.evaluate("window._fvSelIdx=-1;document.getElementById('selArray').value='pole_dipole';rebuildSurvey()")
    p.evaluate("openModal('remote')"); p.wait_for_timeout(400); x = p.inner_text('#modalBody') ; ok('English window has no Arabic', not __import__('re').search('[\u0600-\u06ff]', x), x); p.evaluate("closeModal(true)")
    h = p.evaluate("()=>{const e=document.querySelector('#gwCutBody>.cube-side-hd'),c=getComputedStyle(e);return [e.classList.contains('b3s'),c.backgroundImage,c.borderTopColor,e.innerText]}")
    ok('heads of the small panels look like the grips', h[0] and 'gradient' in h[1] and h[2] == 'rgb(248, 212, 119)' and '✂' not in h[3], h)
    ok('no page errors', not err, err[:2]); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
