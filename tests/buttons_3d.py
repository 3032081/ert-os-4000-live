"""3D buttons of the main and the opening screen, electrodes and bars with depth, Isolate finds a reservoir, depth in metres."""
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
    miss = p.evaluate("B3.list.filter(([q]) => !document.querySelector(q.replace(/\\.(on|btn-purp)$/, ''))).map(x => x[0])"); ok('every button of the list exists', not miss, miss)
    J = "q => [...document.querySelectorAll(q)].filter(e => e.offsetParent && !e.matches('.b3,.hdr-orb,.lang-btn')).map(e => e.id || e.textContent.trim())"
    ok('opening page: every button is a 3D one', p.evaluate(J, '.sp-pill,.sp-orbs button') == [], p.evaluate(J, '.sp-pill,.sp-orbs button'))
    for l in ('ar', 'en', 'fr', 'ja'):
        p.evaluate(f"setLanguage('{l}')"); p.wait_for_timeout(250)
        t = p.evaluate("[...document.querySelectorAll('.b3')].map(e => e.textContent.trim()).filter(t => !/^[\\p{L}\\p{N}]/u.test(t) || /^ℹ/.test(t))"); ok(f'{l}: the word stands without its old sign', [x for x in t if x not in ('🔊', '🔇')] == [], t)
    p.evaluate("setLanguage('ar');applySplashPreset('water');enterApp('new_gps')"); p.wait_for_timeout(1000)
    ok('main screen: every button of the three bars is a 3D one', p.evaluate(J, '.fab-btns button,.ms-row button,.hdr-acts button') == [], p.evaluate(J, '.fab-btns button,.ms-row button,.hdr-acts button'))
    p.evaluate("dockOpen('botTaskbarBody')"); p.wait_for_timeout(300); ok('Tasks: every button is a 3D one', p.evaluate(J, '#botTaskbarBody>button') == [], p.evaluate(J, '#botTaskbarBody>button')); p.keyboard.press('Escape')
    # Isolate and a reservoir
    p.evaluate("()=>{const s=document.getElementById('selArray'),v=[...s.options].map(x=>x.value).find(x=>x.includes('schlum'));s.value=v;S.arr=v;rebuildSurvey(false);S.scanIdx=S.readings.length;window._said=0;const o=isoNote;const f=CanvasRenderingContext2D.prototype.fillText;CanvasRenderingContext2D.prototype.fillText=function(t,...a){if(String(t).includes('العزل'))window._said++;return f.call(this,t,...a)};S.isoOnly=true;setMiniMode('3d');drawMiniSection()}")
    ok('Isolate on a finished water survey shows the reservoir in 3D', p.evaluate("_said") == 0, p.evaluate("_said"))
    p.evaluate("S.isoOnly=false;drawMiniSection();S.scanIdx=5;_said=0;S.isoOnly=true;drawMiniSection()"); ok('Isolate with nothing yet says so', p.evaluate("_said") > 0)
    p.wait_for_timeout(4400); p.evaluate("_said=0;drawMiniSection()"); ok('and the message goes away by itself', p.evaluate("_said") == 0, p.evaluate("_said"))
    ok('a place that was not measured is not called a reservoir', p.evaluate("(()=>{S.calX=.5;S.calZ=.46;updateCalReadout();return calReadout.textContent})()").endswith('لم يُقَس بعد'), p.evaluate("calReadout.textContent"))
    # depth in metres with the spacing in cm
    r = p.evaluate("()=>{S.isoOnly=false;S.scanIdx=S.readings.length;S.unit='cm';toggleMapEnabled();drawFieldSide();const z=S.readings.at(-1).z;return [fvZ.textContent,z]}"); ok('depth is written in metres when the spacing is in cm', r[0].startswith(f'{r[1]:.2f}') and 'سم' not in r[0] and 'cm' not in r[0], r)
    # look of the resistivity chart: flat first, with depth when chosen, and it stays
    px = "()=>{drawFieldSide();const c=document.getElementById('fvRead');return c.toDataURL()}"; one = p.evaluate(px); p.evaluate("openSettings('screen')"); p.wait_for_timeout(400)
    ok('the chart is flat until 3D is chosen', p.evaluate("CHART_LOOK.get()==='2d' && scrChart.value==='2d'")); p.locator('#scrChart').select_option('3d'); two = p.evaluate(px); ok('3D changes the drawing', one != two)
    p.locator('#scrChart').select_option('2d'); ok('2D brings the flat bars back', p.evaluate(px) == one); p.locator('#scrChart').select_option('3d'); ok('the choice is kept on the device', p.evaluate("localStorage.getItem('ert_os_chart_look_v1')") == '3d')
    ok('no page errors', not err, err); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
