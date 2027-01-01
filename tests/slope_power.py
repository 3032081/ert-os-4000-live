"""The sloping ground can be closed completely and comes back with its values; its button stands on the main screen in every screen."""
import pathlib, sys
from playwright.sync_api import sync_playwright
URL = 'file://' + str(pathlib.Path(__file__).resolve().parent.parent / 'index.html'); bad = []
def ok(name, c, extra=''):
    print('ok  ' if c else 'FAIL', name, '' if c else str(extra)[:500])
    if not c: bad.append(name)
START = "getComputedStyle(document.getElementById('splashActions')).display!='none'"
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto(URL); p.wait_for_function(START, timeout=90000)
    p.evaluate("applySplashPreset('gold');enterApp('new_gps');HELP.set({on:false})"); p.wait_for_timeout(800)
    for k in ('map', 'black', 'ground'): p.evaluate('k=>setScreen(k)', k); p.wait_for_timeout(250); ok('the button is on the screen: ' + k, p.evaluate("(()=>{const r=btnSlope.getBoundingClientRect(),e=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return r.width>20&&btnSlope.contains(e)})()"))
    p.evaluate("setScreen('black')"); flat = p.evaluate("JSON.stringify([S.readings.map(r=>[r.rho,r.v]),S.electrodes.map(e=>[e.lat,e.lon])])")
    p.click('#btnSlope'); p.wait_for_timeout(500); ok('it opens the system of the slope', p.evaluate("!!document.getElementById('tpPanel')&&S.openModalId==='settings'"))
    p.click('#tpPower .btn-green'); p.wait_for_timeout(200); p.evaluate("TOPO.pick('src','hill');TOPO.set('high',9);TOPO.set('ang',24)"); p.wait_for_timeout(2500)
    F = "()=>({on:TOPO.on(),up:TOPO.up(),lit:btnSlope.classList.contains('on'),dat:_buildRes2dinvDat('x').includes('Topography'),rep:buildAiReportHtml(getClientMeta(),runAiInterpretation()).includes('مسح على منحدر'),auto:S.topo.auto,v:JSON.stringify([S.readings.map(r=>[r.rho,r.v]),S.electrodes.map(e=>[e.lat,e.lon])])})"
    p.evaluate('S.scanIdx=S.readings.length'); a = p.evaluate(F); ok('on: heights in the file, page in the report, lit', a['on'] and a['up'] and a['lit'] and a['dat'] and a['rep'], {k: a[k] for k in a if k != 'v'})
    p.click('#tpPower .btn-red'); p.wait_for_timeout(600); z = p.evaluate(F); ok('closed: nothing of it is left', not any(z[k] for k in ('on', 'up', 'lit', 'dat', 'rep', 'auto')), {k: z[k] for k in z if k != 'v'}); ok('readings and stakes are those of flat ground', z['v'] == flat)
    ok('the rest of the page sleeps', p.evaluate("[...document.querySelectorAll('#tpPanel>:not(#tpPower)')].every(e=>e.inert)&&!document.querySelector('#tpPower .btn-red')"))
    p.evaluate("closeModal(true);TOPO.watch()"); p.wait_for_timeout(6500); p.reload(); p.wait_for_function(START, timeout=90000); p.evaluate("enterApp('resume');HELP.set({on:false})"); p.wait_for_timeout(1200); ok('still closed after opening again', p.evaluate("!TOPO.on()&&S.topo.off===1&&!S.topo.auto"))
    p.evaluate('S.scanIdx=S.readings.length'); p.click('#btnSlope'); p.wait_for_timeout(400); p.click('#tpPower .btn-green'); p.wait_for_timeout(2500); ok('back with its values', p.evaluate("[TOPO.on(),S.topo.src,S.topo.high,S.topo.ang,S.topo.auto,S.topo.off]") == [True, 'hill', 9, 24, 1, 0], p.evaluate('JSON.stringify(S.topo)')); ok('and its effect', p.evaluate(F)['dat'])
    p.evaluate("S.scanIdx=5;TOPO.power(0)"); ok('not in the middle of a survey', p.evaluate('TOPO.on()')); p.evaluate("S.scanIdx=S.readings.length")
    for l in ('en', 'de', 'ja'): p.evaluate("l=>{setLanguage(l);openSettings('topo')}", l); p.wait_for_timeout(400); t = p.inner_text('#tpPower') + p.inner_text('#btnSlope'); ok('one language: ' + l, not any('\u0600' <= c <= '\u06ff' for c in t), t)
    ok('no page errors', not err, err); b.close()
print('failed:', bad or 'none'); sys.exit(1 if bad else 0)
