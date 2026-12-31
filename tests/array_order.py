"""The survey takes its readings in the order of the array (which electrodes stand, which walk), and the drawing of the injection method shows the same."""
import os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
def ok(name, good, info=''):
    print(('ok   ' if good else 'FAIL ') + name, '' if good else info)
    if not good: bad.append(name)
SET = "([k,n])=>{selCount.value=n;selArray.value=k;rebuildSurvey(false)}"
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e)))
    p.route('http**://**/*', lambda r: r.abort()); p.goto('file://' + ROOT + '/index.html')
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate("enterApp('new_gps')"); p.wait_for_timeout(900)
    keys = p.evaluate("[...selArray.options].map(o=>o.value)")
    for n in (16, 48):
        for k in keys:
            p.evaluate(SET, [k, n]); r = p.evaluate("""()=>{const id=q=>[q.a,q.b,q.m,q.n].join('-'),R=S.readings.map(id),has=new Set(R),W=workOrder(S.arr,S.count).map(id).filter(x=>has.has(x)),G=ARR_GUIDE.steps(S.arr).map(q=>q.join('-'));
              return {n:R.length,uniq:has.size,same:R.join()===W.join(),guide:S.count>24||G.join()===R.join(),all:new Set(arrayQuads(S.arr,S.count).map(id)).size===new Set(workOrder(S.arr,S.count).map(id)).size,seq:S.readings.every((d,i)=>d.seq===i+1)}}""")
            ok(f'{k} {n}: survey and drawing follow the array ({r["n"]})', r['n'] and r['n'] == r['uniq'] and r['same'] and r['guide'] and r['all'] and r['seq'], r)
    # what the arrays are known for: the potential pair stands still (or walks between fixed A and B) while the current electrodes work
    q = lambda k: (p.evaluate(SET, [k, 16]), p.evaluate("S.readings.slice(0,4).map(q=>[q.a,q.b,q.m,q.n])"))[1]
    v = q('schlum'); ok('Wenner-Schlumberger: M and N stand while A and B open', len({(x[2], x[3]) for x in v[:1]}) == 1 and all((x[2], x[3]) == (v[1][2], v[1][3]) for x in v[1:3]) or v[0][2:] == v[1][2:], v)
    v = q('gradient'); ok('Multi-Gradient: A and B stand while M and N walk', v[0][:2] == v[1][:2] == v[2][:2] and v[0][2] + 1 == v[1][2], v)
    v = q('dipole'); ok('Dipole-Dipole: A and B stand while M and N go away', v[0][:2] == v[1][:2] == v[2][:2] and v[0][2] < v[1][2], v)
    # a survey stopped half way in an older version keeps the readings it had
    p.evaluate(SET, ['dipole', 16]); old = p.evaluate("()=>{S.ord=1;orderReadings();S.scanIdx=20;saveLastSession();const k=Object.keys(localStorage).find(k=>(localStorage[k]||'').includes('readingsCount')&&(localStorage[k]||'').includes('miniMode'));const d=JSON.parse(localStorage[k]);delete d.ord;window.saveLastSession=()=>{};localStorage[k]=JSON.stringify(d);return [k,S.readings.slice(0,20).map(quadKey)]}")
    d = p.evaluate("k=>localStorage[k]", old[0]); p.add_init_script(f"if(!sessionStorage.o){{sessionStorage.o=1;localStorage[{old[0]!r}]={d!r}}}"); p.goto('file://' + ROOT + '/index.html')
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate("enterApp('resume')"); p.wait_for_timeout(700)
    r = p.evaluate("[S.scanIdx,S.readings.slice(0,20).map(quadKey)]"); ok('half a survey of an older version keeps its 20 readings', r == [20, old[1]], r)
    p.evaluate("resetSurveyScan();startSurveyScan()"); p.wait_for_timeout(150); ok('and a new start takes the order of the array', p.evaluate("S.ord===2&&S.readings[0].a===workOrder('dipole',16)[0].a&&S.readings.slice(0,3).every((q,i)=>quadKey(q)===quadKey(workOrder('dipole',16)[i]))"))
    ok('no page errors', not err, err); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
