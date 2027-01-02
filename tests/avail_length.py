"""Free length beside the wanted depth, and expected quality and error in the work card: python3 tests/avail_length.py"""
import pathlib, re, sys
from playwright.sync_api import sync_playwright
bad = []
def check(n, ok, x=''):
    print('ok ' if ok else 'BAD', n, x if not ok else '')
    if not ok: bad.append(n)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); url = (pathlib.Path(__file__).resolve().parents[1] / 'index.html').as_uri(); p.goto(url)
    ready = lambda: p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); ready(); p.evaluate("()=>{applySplashPreset('void');enterApp('new_gps');HELP.set({on:false})}"); p.wait_for_timeout(500)
    st = "()=>{const q=AVAIL.state();return [q&&q.ok,q&&q.need,q&&q.reach,q&&q.other,availTxt.textContent,(S.count-1)*spM(),maxReachM(),S.arr]}"
    go = lambda d, l: p.evaluate("([d,l])=>{inpTargetDepth.value=d;onTargetDepthInput();AVAIL.input(l)}", [d, l])
    check('empty: no limit and no buttons', p.evaluate("()=>AVAIL.state()===null&&!btnAvailFit.textContent&&!btnAvailArr.textContent"))
    for d, l in ((10, 100), (15, 60), (30, 60), (80, 50), (5, 24)):
        go(d, l); q = p.evaluate(st); check(f'{d} m in {l} m: the answer follows the calculation', q[0] == (q[1] <= l * 1.0001) and ('غير متاح' in q[4]) == (not q[0]) and (q[0] or abs(q[2] - d * l / q[1]) < .01), q)
        p.evaluate("AVAIL.fit()"); r = p.evaluate(st); check('  the line stays inside the length and reaches the depth or the greatest one', r[5] <= l + .01 and r[6] >= min(d, q[2]) * .985, r)
        o = p.evaluate("AVAIL.state().other")
        if o: p.evaluate("AVAIL.swap()"); r = p.evaluate(st); check(f'  {o} reaches the depth in that length', r[7] == o and r[5] <= l + .01 and r[6] >= d * .985 and r[0], r); p.evaluate("()=>{selArray.value='dipole';rebuildSurvey(false)}")
        p.evaluate("autoFitMatrixToDepth()"); r = p.evaluate(st); check('  the automatic setting stays inside it too', r[5] <= l + .01, r); p.evaluate("()=>{selArray.value='dipole';rebuildSurvey(false)}")
    z = p.evaluate("()=>{const n=selCount.value,was=[S.count,S.spacingVal];selCount.value='128';S.count=128;rebuildSurvey(true);AVAIL.input(10);const a=spM();AVAIL.fit();autoFitMatrixToDepth();const o=[a,spM(),(S.count-1)*spM()];selCount.value=n;S.count=+n;rebuildSurvey(true);return o}"); check('a length too short for all the electrodes changes nothing', z[0] == z[1], z)
    go(15, 60); p.evaluate("()=>{S.scanning=true;window._l=(S.count-1)*spM();AVAIL.fit();S.scanning=false}"); check('locked during a survey', p.evaluate("Math.abs(window._l-(S.count-1)*spM())<1e-9"))
    q = p.evaluate("()=>{selArray.value='dipole';rebuildSurvey(false);const o=[];for(const a of [2,5,10]){inpSpacing.value=a;S.unit='m';selUnit.value='m';S.spacingVal=a;rebuildSurvey(false);const v=AVAIL.quality();o.push([v.err,v.worst])}return o}"); check('a wider line has a weaker signal: more error', q[0][0] <= q[1][0] <= q[2][0] and all(2 <= x[0] <= x[1] for x in q), q)
    p.evaluate("()=>{openSettings('ctl')}"); p.wait_for_timeout(300); m = p.locator('#modalBody [data-sync=inpAvailLen]').first; m.fill('42'); p.wait_for_timeout(200); check('the copy in the settings writes the same value', p.evaluate("AVAIL.len()") == 42 and '42' in p.locator('#modalBody [data-sync-text=availTxt]').first.inner_text()); p.evaluate("closeModal(true)")
    for l in ('ar', 'en'):
        p.evaluate("l=>{setLanguage(l);document.getElementById('workGuideCard').classList.remove('min','cp-collapsed');updateWorkGuideCard()}", l); p.wait_for_timeout(400); t = p.evaluate("wgQual.innerText+' '+availTxt.textContent"); check(f'{l}: card and answer in one language', (l == 'ar') == bool(re.search('[\u0600-\u06ff]', t)) and t.count('%') >= 2 and 'NaN' not in t and 'undefined' not in t, t)
    p.wait_for_timeout(300); p.goto(url); ready(); check('the length is kept on the device', p.evaluate("AVAIL.len()") == 42); check('no page error', not err, err); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
