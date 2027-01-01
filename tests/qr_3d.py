# The QR codes of the about window in the 3D look are read by a real reader, in several sizes; full screen stays on every page of the settings
import os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
def ok(name, good, info=''):
    print(('ok   ' if good else 'FAIL ') + name, '' if good else info)
    if not good: bad.append(name)
try: import cv2, numpy as np
except ImportError: cv2 = None
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e)))
    p.route('http**://**/*', lambda r: r.abort()); p.goto('file://' + ROOT + '/index.html')
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate("LOOK.set('3d');enterApp('new_gps');openModal('about')"); p.wait_for_timeout(500)
    q = p.locator('#aboutWaQrGrid .qr3'); ok('two codes with depth', q.count() == 2, q.count())
    if cv2:
        for i, n in enumerate(('201097162516', '201065447798')):
            img = cv2.imdecode(np.frombuffer(q.nth(i).screenshot(), np.uint8), 1)
            got = [cv2.QRCodeDetector().detectAndDecode(cv2.copyMakeBorder(cv2.resize(img, None, fx=f, fy=f, interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC), 30, 30, 30, 30, cv2.BORDER_CONSTANT, value=(60, 25, 10)))[0] for f in (1, 1.5, 2, 3)]
            ok(f'code {i + 1} is read and holds its number', sum(g == 'https://wa.me/' + n for g in got) >= 3, got)
    else: print('no reader here: the codes were not read')
    ok('the about window does not scroll sideways', p.evaluate("modalBody.scrollWidth<=modalBody.clientWidth+1"))
    p.evaluate("LOOK.set('2d');closeModal(true);openModal('about')"); ok('2D look: the flat codes', p.evaluate("document.querySelectorAll('#aboutWaQrGrid svg').length") == 2 and q.count() == 0)
    p.evaluate("LOOK.set('3d');closeModal(true);openSettings('home');document.getElementById('modalMaxBtn').click()")
    small = [k for k in p.evaluate("SET_NAV.map(x=>x[0])") if not p.evaluate("k=>{openSettings(k);return document.querySelector('#modalBg .modal').classList.contains('modal-full')}", k)]
    ok('full screen stays on every page of the side list', not small, small)
    p.evaluate("openSettings('W:mcu');document.getElementById('modalMaxBtn').click()"); ok('made smaller on one page, smaller on the others', not p.evaluate("(()=>{openSettings('offline');return document.querySelector('#modalBg .modal').classList.contains('modal-full')})()"))
    hid = []
    for k in p.evaluate("SET_NAV.map(x=>x[0]).filter(k=>k!=='home')"):
        p.evaluate("k=>openSettings(k)", k); p.wait_for_timeout(160)
        if not p.evaluate("(()=>{const n=document.getElementById('setNav').getBoundingClientRect(),o=document.querySelector('#setNav .on').getBoundingClientRect();return o.top>=n.top-1&&o.bottom<=n.bottom+1})()"): hid.append(k)
    ok('the chosen line of the side list is in view', not hid, hid)
    # the two boxes of the work area are grips; the window of the serial port is above everything else, also while it moves
    p.evaluate("closeModal(true);HELP.set({on:false});if(!document.body.classList.contains('map-off'))toggleMapEnabled()"); p.wait_for_timeout(900)
    for el, txt, other in (('floatBot', 'lineInfoTxt', 'workGuideCard'), ('workGuideCard', 'wgHeadTitle', 'floatBot')):
        r = p.locator('#' + el).bounding_box(); o = p.locator('#' + other).bounding_box(); ok(f'{el}: a grip on the lower edge beside the other', r['height'] < 32 and abs(r['y'] + r['height'] - o['y'] - o['height']) < 2 and (r['x'] >= o['x'] + o['width'] or o['x'] >= r['x'] + r['width']), (r, o))
        t = p.locator('#' + txt).bounding_box(); p.mouse.click(t['x'] + 12, t['y'] + 6); ok(f'{el}: a press on its name opens it', not p.evaluate("i=>document.getElementById(i).classList.contains('min')", el)); p.mouse.click(600, 250); p.wait_for_timeout(120)
    p.evaluate("_toggleMcuSerialHud()"); under = []
    def top(): return p.evaluate("(()=>{const r=mcuSerialHud.getBoundingClientRect(),o=[];for(let i=1;i<8;i++)for(let j=1;j<5;j++){const e=document.elementFromPoint(r.left+r.width*i/8,r.top+r.height*j/5);if(!e||!e.closest('#mcuSerialHud'))o.push(e&&(e.id||e.className))}return o})()")
    h = p.locator('#mcuSerialHdr b').bounding_box(); p.mouse.move(h['x'] + 8, h['y'] + 6); p.mouse.down()
    for x, y in ((700, 20), (1300, 60), (1300, 400), (700, 720), (30, 300), (640, 90)): p.mouse.move(x, y, steps=3); under += top()
    p.mouse.up(); p.evaluate("openSettings('home')"); under += top(); ok('the serial window is above the buttons, panels and windows', not under, under[:6]); p.evaluate("closeModal(true);_toggleMcuSerialHud()")
    ok('no page errors', not err, err[:3]); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
