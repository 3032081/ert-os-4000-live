"""The realistic ground: third main screen, drawn from the readings, with its own choices, its own page in the settings and in the report."""
import json, pathlib, sys
from playwright.sync_api import sync_playwright
URL = 'file://' + str(pathlib.Path(__file__).resolve().parent.parent / 'index.html'); bad = []
def ok(name, c, extra=''):
    print('ok  ' if c else 'FAIL', name, '' if c else extra)
    if not c: bad.append(name)
PX = "(()=>{const c=gwView,x=c.getContext('2d'),d=x.getImageData(0,0,c.width,c.height).data;let h=0;for(let i=0;i<d.length;i+=404)h=(h*31+d[i]+d[i+1]*3+d[i+2]*7)%1e9;return h})()"
with sync_playwright() as pw:
    b = pw.chromium.launch(); sizes = ((1280, 720), (1366, 768), (1920, 1080))
    for k, (w, h) in enumerate(sizes):
        p = b.new_page(viewport=dict(width=w, height=h)); err = []; p.on('pageerror', lambda e: err.append(str(e)))
        def net(r):
            u = r.request.url
            if 'macrostrat.org' in u: return r.fulfill(json={'success': {'data': [{'lith': 'sedimentary', 'name': ''}, {'lith': 'limestone', 'name': 'x'}]}}, headers={'access-control-allow-origin': '*'})
            r.abort()
        p.route('http**://**/*', net); p.goto(URL); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); n = f'{w}: '
        p.evaluate("applySplashPreset('void');enterApp('new_gps');HELP.set({on:false});S.scanIdx=S.readings.length;setScreen('map')"); p.wait_for_timeout(300)
        q = []; 
        for _ in range(4): q.append(p.evaluate("screenNow()+getComputedStyle(groundView).display[0]+getComputedStyle(mapOff).display[0]")); p.evaluate("nextScreen()"); p.wait_for_timeout(150)
        ok(n + 'map, black, ground, map', q == ['mapnn', 'blackng', 'groundbn', 'mapnn'], q); p.evaluate("setScreen('ground')"); p.wait_for_timeout(1200); p.evaluate('GROUND.draw(false)')
        ok(n + 'drawn by the graphics card', p.evaluate('GROUND.works()')); o = p.evaluate("[...document.querySelectorAll('#gwBar .btn')].map(e=>{const r=e.getBoundingClientRect(),t=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return r.width?e.contains(t):true})"); ok(n + 'every button of the bar can be pressed', all(o), o)
        ok(n + 'the simulation notice is on the screen', 'محاكاة' in p.inner_text('#gwNote'))
        if k == 0:
            a = p.evaluate(PX); p.evaluate("GROUND.turn(.4,.6)"); p.wait_for_timeout(500); p.evaluate('GROUND.draw(false)'); ok('it turns', p.evaluate(PX) != a); v = {}
            for s, x in (('sys', 'full'), ('sys', 'glass'), ('sys', 'real'), ('soil', 'clay'), ('shape', 'fold'), ('hi', 'rock'), ('cut', 'corner'), ('bg', 'studio')): c = p.evaluate(PX); p.evaluate("([a,b])=>{GROUND.set(a,b);GROUND.draw(false)}", [s, x]); v[s + x] = p.evaluate(PX) != c
            ok('every choice changes the picture', all(v.values()), v); rd = p.evaluate("JSON.stringify(S.readings.map(r=>r.rho))"); p.evaluate("GROUND.reset();GROUND.set('mode','2d');GROUND.draw(false)"); ok('no choice changes a reading', p.evaluate("JSON.stringify(S.readings.map(r=>r.rho))") == rd)
            r = p.evaluate("(()=>{const r=gwView.getBoundingClientRect(),G=GROUND.state().G,q=[.5,G.k.lo[1],.4],s=G.proj(q),b=G.pick(s.x,s.y);return [r.x+s.x*r.width/G.W,r.y+s.y*r.height/G.H,b[0],b[2]]})()"); ok('a place on the screen is the place in the ground', abs(r[2] - .5) < .01 and abs(r[3] - .4) < .02, r)
            p.mouse.click(r[0], r[1]); p.wait_for_timeout(300); z = p.evaluate('[S.calX,S.calZ]'); ok('a press chooses it on every drawing', abs(z[0] - .5) < .02 and abs(z[1] - .4) < .04, z)
            p.evaluate("S.calX=.3;GROUND.range('a');S.calX=.7;GROUND.range('b');GROUND.draw(false)"); ok('start and end', p.evaluate('[S.calX1,S.calX2]') == [.3, .7]); x = p.evaluate("(()=>{const r=gwView.getBoundingClientRect(),G=GROUND.state().G,s=G.proj([.3,G.k.lo[1],.6]),e=G.proj([.2,G.k.lo[1],.6]);return [r.x+s.x,r.y+s.y,r.x+e.x]})()"); p.mouse.move(x[0], x[1]); p.mouse.down(); p.mouse.move(x[2] - 2, x[1], steps=5); p.mouse.move(x[2], x[1]); p.mouse.up(); ok('the start is dragged', abs(p.evaluate('S.calX1') - .2) < .02, p.evaluate('S.calX1')); p.evaluate("GROUND.range()"); ok('marks go away', p.evaluate('S.calX1') is None)
            f = p.evaluate("(()=>{const s=GROUND.soil();return [s.key,s.fit,Math.round(s.med)]})()"); ok('the proposed soil holds the median in its published range', f[0] in f[1], f); p.evaluate("TOPO.ground()"); p.wait_for_timeout(600); g = p.evaluate("[TOPO.site()&&TOPO.site().kind,GROUND.why()]"); ok('the kind of ground comes from the map too', g[0] == 'lime' and 'limestone' in g[1], g); ok('the page says that resistivity alone proves no soil', 'وحدها لا تحدد' in g[1])
            p.evaluate("S.groundOn&&0;GROUND.set('mode','3d')"); t = p.evaluate("(()=>{S.scanIdx=Math.floor(S.readings.length/2);drawMiniSection();GROUND.draw(false);const v=GROUND.volume();let m=0;for(let i=1;i<v.d.length;i+=4)m+=v.d[i];S.scanIdx=S.readings.length;GROUND.draw(false);const u=GROUND.volume();let a=0;for(let i=1;i<u.d.length;i+=4)a+=u.d[i];return [m,a]})()"); ok('it grows with the survey', 0 < t[0] < t[1], t)
            p.evaluate("openSettings('ground')"); p.wait_for_timeout(400); ok('a page of its own in the settings', p.locator('#modalBody [data-gk]').count() >= 14); p.evaluate('closeModal(true)')
            for l in ('en', 'fr', 'zh', 'ar'):
                p.evaluate("l=>setLanguage(l)", l); p.wait_for_timeout(250); p.evaluate("GROUND.sheet(true)"); p.wait_for_timeout(250); t = p.inner_text('#groundView'); ar = any('\u0600' <= c <= '\u06ff' for c in t); ok(l + ': one language', ar == (l == 'ar'), t[:300]); p.evaluate("GROUND.sheet(false)")
            p.evaluate("openModal('ai_report')"); p.wait_for_timeout(5000); q = p.evaluate("(()=>{const e=[...document.querySelectorAll('.rep-page')].find(x=>x.querySelector('.rep-page-h').textContent.includes('الأرض الواقعية: مقطع ومجسم'));return e?[e.querySelectorAll('img').length,!!e.querySelector('.rep-sim'),e.innerText.includes('وحدها')]:0})()"); ok('its page in the report: two pictures, the notice, the warning', q == [2, True, True], q); p.evaluate('closeModal(true)')
            p.reload(); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); ok('the screen is remembered', p.evaluate('screenNow()') == 'ground')
        if k == 1: # the names of the colours follow the language for every kind of work
            r = p.evaluate("(()=>{setLanguage('en');const o=[];for(const k of Object.keys(SP_PRESETS)){applySplashPreset(k);S.scanIdx=S.readings.length;for(let v=5;v<2e4;v*=1.25){const t=L10N.txt(rhoZoneLabel(v));if(/[\u0600-\u06ff]/.test(t))o.push(k+': '+t)}}setLanguage('ar');return [...new Set(o)]})()"); ok('names of the colours: one language', not r, r[:6])
        ok(n + 'no page errors', not err, err[:3]); p.close()
    b.close()
print('failed:', bad or 'none'); sys.exit(1 if bad else 0)
