# One button checks the electrodes and then starts the survey (owner, 2027-01-02, 13:02)
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1280, height=720)); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri()); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.evaluate("HELP.set({on:false}); S.simSpeed = 20; rebuildSurvey(true)")
    fresh = "rc => { closeModal(true); S.scanning = S.checking = false; S.scanIdx = 0; S.unsaved = false; S.electrodes.forEach((e, i) => { e.checked = false; e.rc = i === 3 ? rc : 1; }); syncScanBtns(); }"
    word = "btnRunBelow.textContent.trim()"; state = "[S.checking, S.scanning, S.openModalId || '']"
    p.evaluate(fresh, 1); p.wait_for_timeout(300); w = p.evaluate("btnRunBelow.offsetWidth"); ok('the button says that it checks first', 'فحص ثم مسح' in p.evaluate(word), p.evaluate(word))
    p.click('#btnRunBelow'); ok('a press starts the check', p.evaluate(state) == [True, False, ''], p.evaluate(state)); p.wait_for_function("S.scanning", timeout=9000); ok('good electrodes: the survey starts by itself, no window', p.evaluate("S.openModalId || ''") == ''); p.wait_for_timeout(200)
    ok('then the button has its usual word and the same width', 'تشغيل المسح' in p.evaluate(word) and p.evaluate("btnRunBelow.offsetWidth") == w, [p.evaluate(word), w, p.evaluate("btnRunBelow.offsetWidth")])
    p.evaluate(fresh, 9); p.click('#btnRunBelow'); p.wait_for_function("S.openModalId === 'poor'", timeout=9000); ok('a poor electrode: it does not start, it asks and names it', p.evaluate(state)[:2] == [False, False] and p.inner_text('#modalBody .mono') == '4'); p.screenshot(path='/tmp/poor.png')
    p.click('#modalBody .btn-red'); p.wait_for_timeout(300); ok('do not start: nothing runs', p.evaluate(state) == [False, False, ''], p.evaluate(state))
    p.evaluate(fresh, 9); p.click('#btnRunBelow'); p.wait_for_function("S.openModalId === 'poor'", timeout=9000); p.click('#modalBody .btn-gold'); p.wait_for_timeout(200); ok('fix and start', p.evaluate("S.scanning && S.electrodes[3].rc < 2"))
    p.evaluate(fresh, 1); p.click('#btnRunBelow'); p.wait_for_timeout(250); p.click('#btnPauseBelow'); p.wait_for_timeout(2600); ok('paused during the check: the survey never starts on its own', p.evaluate(state) == [False, False, ''], p.evaluate(state))
    p.evaluate(fresh, 1); p.click('#btnTestBelow'); p.wait_for_function("!S.checking", timeout=9000); p.wait_for_timeout(300); ok('the check alone starts nothing', p.evaluate("!S.scanning")); p.click('#btnRunBelow'); ok('checked already: it starts at once', p.evaluate("S.scanning"))
    p.evaluate(fresh, 1); p.click('#btnRunBelow'); p.evaluate("S.fsm = 'FAULT_LATCHED'"); p.wait_for_function("!S.checking", timeout=9000); p.wait_for_timeout(300); ok('a fault during the check: no survey, and the fault stays', p.evaluate("!S.scanning && S.fsm === 'FAULT_LATCHED'")); p.click('#btnRunBelow'); ok('with a fault a press starts nothing', p.evaluate("!S.scanning && !S.checking && S.fsm === 'FAULT_LATCHED'")); p.evaluate("S.fsm = 'IDLE'")
    p.evaluate(fresh, 9); p.evaluate("setLanguage('en')"); p.wait_for_timeout(400); ok('English button', 'Check, then scan' in p.evaluate(word), p.evaluate(word)); p.click('#btnRunBelow'); p.wait_for_function("S.openModalId === 'poor'", timeout=9000); p.wait_for_timeout(300); t = p.evaluate("modalTitle.innerText + modalBody.innerText"); ok('no Arabic in the English window', not any('\u0600' <= c <= '\u06ff' for c in t), t)
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
