"""ERT-4000 AI: a colour system calculated from all the others, its page in the report and the picture of the ground."""
import pathlib, sys
from playwright.sync_api import sync_playwright
URL = 'file://' + str(pathlib.Path(__file__).resolve().parent.parent / 'index.html'); bad = []
def ok(name, c, extra=''):
    print('ok  ' if c else 'FAIL', name, '' if c else extra)
    if not c: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto(URL)
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); p.evaluate("applySplashPreset('gold');enterApp('new_gps');HELP.set({on:false});S.scanIdx=S.readings.length"); p.wait_for_timeout(500)
    rho = p.evaluate("JSON.stringify(S.readings.map(d=>d.rho))"); p.evaluate("COLOR_UI.setPal('ertai')"); st = p.evaluate("COLOR_PALS.ertai.stops")
    ok('stops go from 0 to 1, upwards', st[0][0] == 0 and st[-1][0] == 1 and all(a[0] < b_[0] for a, b_ in zip(st, st[1:])), st[:3]); ok('the limits are those of the readings', p.evaluate("S.colorCfg.auto")); ok('the readings are the same', p.evaluate("JSON.stringify(S.readings.map(d=>d.rho))") == rho)
    ok('the same colours are counted once', p.evaluate("new Set(ANA.LINES.map(l=>JSON.stringify(COLOR_PALS[l[0]].stops))).size===ANA.LINES.length&&Object.keys(COLOR_PALS).length===ANA.LINES.length+4"))
    for k in ('gold', 'void', 'water'): p.evaluate("k=>{applySplashPreset(k,null,true);COLOR_UI.setPal('ertai')}", k); p.wait_for_timeout(600); p.evaluate('S.scanIdx=S.readings.length'); q = p.evaluate('ANA.judge(runAiInterpretation().anomalies).map(j=>j.ai.d)'); ok(k + ': every target stands out from its ground in the natural colours', q and all(d >= 25 for d in q), q)
    p.evaluate("applySplashPreset('gold',null,true);S.scanIdx=S.readings.length"); p.wait_for_timeout(600); st = p.evaluate("COLOR_PALS.ertai.stops")
    s1 = str(st); p.evaluate("applySplashPreset('water',null,true);S.scanIdx=S.readings.length"); p.wait_for_timeout(900); ok('another survey, other places', str(p.evaluate("COLOR_PALS.ertai.stops")) != s1)
    for k in ('gold', 'void', 'water'):
        p.evaluate("k=>{applySplashPreset(k,null,true);S.scanIdx=S.readings.length}", k); p.wait_for_timeout(700); r = p.evaluate("(()=>{const c=ANA.real(),{width:w,height:h}=c,x=c.getContext('2d'),T=runAiInterpretation().anomalies,a=T[0],Lm=(S.count-1)*spM(),zE=effDepth(),at=(u,v)=>{const d=x.getImageData((.065+u*.745)*w-8,(.35+v*.55)*h-8,16,16).data;let s=[0,0,0];for(let i=0;i<d.length;i++)if(i%4<3)s[i%4]+=d[i]/256;return s};return {b:at(a.x/Lm,a.z/zE),g:at(.5,.09),img:ANA.image(T).length}})()")
        L = lambda c: sum(c) / 3; ok(k + ': the body looks as the kind of work says', {'gold': L(r['b']) > L(r['g']) + 50, 'void': L(r['b']) < 60, 'water': r['b'][2] > r['b'][0] + 30}[k], r); ok(k + ': a picture', r['img'] > 50000)
    p.evaluate("applySplashPreset('gold',null,true);S.scanIdx=S.readings.length;openModal('ai_report')"); p.wait_for_timeout(900)
    for l in ('ar', 'en', 'de', 'zh'):
        p.evaluate("l=>setLanguage(l)", l); p.wait_for_timeout(600); q = p.evaluate("(()=>{const P=[...document.querySelectorAll('#aiReportPreviewWrap .rep-page')],a=P.at(-4),b=P.at(-3);return {rows:a.querySelectorAll('tbody tr').length,sim:!!a.querySelector('.rep-sim')&&!!b.querySelector('.rep-sim'),img:b.querySelectorAll('img').length,gold:[a,b].every(e=>e.querySelector('.rep-box.gold')),t:a.innerText+b.innerText,w:a.scrollWidth<=a.clientWidth+2}})()")
        ok(l + ': the two pages', q['rows'] == 16 and q['sim'] and q['img'] == 1 and q['gold'] and q['w'], {k: v for k, v in q.items() if k != 't'}); ok(l + ': one language', l == 'ar' or not any('\u0600' <= c <= '\u06ff' for c in q['t']), q['t'][:300])
    p.evaluate("closeModal(true);setLanguage('ar')")
    for k, hi, lo in (('gold', True, True), ('void', True, False), ('water', False, True)):
        p.evaluate("k=>{applySplashPreset(k,null,true);COLOR_UI.setPal('ertai')}", k); p.wait_for_timeout(600); p.evaluate("S.scanIdx=S.readings.length"); q = p.evaluate("(()=>{const l=ANA.limits(true);return [!!l.hi,!!l.lo]})()"); ok(k + ': only agreed targets get a colour', q == [hi, lo], q)
    p.evaluate("applySplashPreset('gold',null,true);S.scanIdx=S.readings.length"); p.wait_for_timeout(500); c = {}
    for m in ('real', 'vivid', 'own'): p.evaluate("m=>{ANA.setTarget('m',m);if(m==='own'){ANA.setTarget('hi','#00ff00')}}", m); c[m] = p.evaluate("ertColorRgb(4000)")
    ok('colour of a target: material, red, or the one chosen', min(c['real']) > 200 and c['vivid'][0] > 100 and c['vivid'][1] < 60 and c['own'][1] > c['own'][0] + 60, c); ok('the ground keeps its colour', p.evaluate("(()=>{const a=ertColorRgb(120).join();ANA.setTarget('m','real');return a===ertColorRgb(120).join()})()"))
    p.evaluate("S.scanIdx=5"); ok('no colour of a target before the survey is finished', p.evaluate("(()=>{const l=ANA.limits(true);return !l.hi&&!l.lo})()")); p.evaluate("S.scanIdx=S.readings.length;COLOR_UI.setPal('ert4k')"); s = p.evaluate("COLOR_PALS.ert4k.stops"); f = p.evaluate("COLOR_PALS.ert4f.stops"); ok('ERT-4000 is placed for the survey, ERT-4000 Fixed is not', str(s) != str(f) and s[0][0] == 0 and s[-1][0] == 1 and all(a[0] < b_[0] for a, b_ in zip(s, s[1:])), s[:3]); p.evaluate("applySplashPreset('water',null,true);S.scanIdx=S.readings.length"); p.wait_for_timeout(500); ok('another survey: the fixed one is the same', p.evaluate("COLOR_PALS.ert4f.stops") == f and p.evaluate("COLOR_PALS.ert4k.stops") != s)
    ok('ERT-4000 follows what most systems agree on, not the targets', p.evaluate("(()=>{applySplashPreset('gold',null,true);S.scanIdx=S.readings.length;const c=ANA.sens(),n=c.share.length,d=i=>c.e[i+1]-c.e[i],m=f=>{const v=c.share.map((q,i)=>[q,d(i)]).filter(f).map(q=>q[1]);return v.reduce((a,b)=>a+b,0)/Math.max(1,v.length)};return c.share.every(q=>q>=0&&q<=1)&&m(q=>q[0]>=.6)>m(q=>q[0]<=.3)})()"))
    ok('no page errors', not err, err[:3])
print('failed:', bad or 'none'); sys.exit(1 if bad else 0)
