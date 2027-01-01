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
        p.evaluate("k=>openSettings(k)", k); p.wait_for_timeout(60)
        if not p.evaluate("(()=>{const n=document.getElementById('setNav').getBoundingClientRect(),o=document.querySelector('#setNav .on').getBoundingClientRect();return o.top>=n.top-1&&o.bottom<=n.bottom+1})()"): hid.append(k)
    ok('the chosen line of the side list is in view', not hid, hid)
    ok('no page errors', not err, err[:3]); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
