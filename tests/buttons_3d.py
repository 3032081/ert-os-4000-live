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
    miss = p.evaluate("B3.list.filter(([q]) => !q.includes('cube-side-hd') /* made when their screen opens */ && !document.querySelector(q.replace(/\\.(on|btn-purp|btn-ct3?|btn-mr3?|btn-xr3?)$/, ''))).map(x => x[0])"); ok('every button of the list exists', not miss, miss)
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
    # one look for the whole program: 3D first, flat when chosen, and it stays
    px = "()=>{drawFieldSide();return ['fvRead','fvElec'].map(i=>document.getElementById(i).toDataURL())}"; one = p.evaluate(px); p.evaluate("openSettings('screen')"); p.wait_for_timeout(400)
    ok('3D is the first look', p.evaluate("LOOK.is3() && scrLook.value==='3d' && getComputedStyle(document.getElementById('btnRunBelow'),'::before').borderRadius==='50%'"))
    p.locator('#scrLook').select_option('2d'); p.wait_for_timeout(300); two = p.evaluate(px); ok('2D changes the electrodes and the bars', one[0] != two[0] and one[1] != two[1])
    ok('2D: no balls, the older signs are back', p.evaluate("!document.querySelector('.b3,.b3s') && /^▶/.test(document.getElementById('btnRunBelow').textContent.trim()) && css3d.media==='not all' && repCss3.media==='not all' && !repStyles().includes('with depth')"), p.evaluate("btnRunBelow.textContent"))
    ok('the choice is kept on the device', p.evaluate("localStorage.getItem('ert_os_look_v1')") == '2d'); p.locator('#scrLook').select_option('3d'); p.wait_for_timeout(300)
    ok('3D brings everything back', p.evaluate(px) == one and p.evaluate("btnRunBelow.matches('.b3') && !/^▶/.test(btnRunBelow.textContent.trim()) && repStyles().includes('with depth')"))
    W = "Math.round(parseFloat(getComputedStyle(document.getElementById('btnRunBelow'),'::before').width))"; w0 = p.evaluate(W); p.locator('[data-help-key="#icoSize"]').last.click(); p.locator('[data-help-key="#icoSize"]').last.click(); ok('the icons grow with +', p.evaluate(W) > w0 and p.evaluate("icoVal.textContent") == '120%', p.evaluate("icoVal.textContent"))
    p.evaluate("LOOK.size(150)"); p.wait_for_timeout(300); ok('at 150% nothing makes the page wider', p.evaluate("document.documentElement.scrollWidth <= innerWidth")); p.evaluate("LOOK.reset()"); p.evaluate("closeModal(true)")
    # first start: the program asks, before anything else can be pressed
    q = b.new_context(viewport=dict(width=1366, height=768)).new_page(); q.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>false})"); q.route('http**://**/*', lambda r: r.abort()); held = []; q.route('**/maplibre-gl.js', lambda r: held.append(r)); q.goto('file://' + ROOT + '/index.html', wait_until='commit'); q.wait_for_selector('.sp-orbs', state='attached')
    for _ in range(100):
        if held: break
        q.wait_for_timeout(100)
    ok('the opening page has depth before the program itself is there', q.evaluate("typeof L10N === 'undefined' && document.querySelectorAll('.sp-pill.b3').length === 5 && !/^🥇/.test(document.querySelector('.sp-pill').textContent)")); held[0].continue_()
    q.wait_for_selector('#lookAsk', timeout=60000); q.locator('#lookAsk [data-look="2d"]').click(); q.wait_for_timeout(300); ok('first start asks and keeps the answer', q.evaluate("!document.getElementById('lookAsk') && !LOOK.is3() && localStorage.getItem('ert_os_look_v1')==='2d' && /🥇/.test(document.querySelector('.sp-pill').textContent)"), q.evaluate("document.querySelector('.sp-pill').textContent"))
    q.unroute('**/maplibre-gl.js'); q.reload(); q.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); q.wait_for_timeout(300); ok('and does not ask again', q.evaluate("!document.getElementById('lookAsk') && !document.querySelector('.b3')"))
    ok('no page errors', not err, err); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
