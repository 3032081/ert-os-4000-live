"""Survey planner of the assistant: all kinds of work and the survey length: python3 tests/planner.py"""
import pathlib, re, sys
from playwright.sync_api import sync_playwright
bad = []
def check(n, ok, x=''):
    print('ok ' if ok else 'BAD', n, x if not ok else '')
    if not ok: bad.append(n)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto((pathlib.Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); p.evaluate("()=>{applySplashPreset('gold');enterApp('new_gps');HELP.set({on:false})}")
    plan = lambda **a: p.evaluate("a=>{const r=ERT_AI_VOICE.computePlan(a);return {...r.plan,html:r.html}}", a)
    P = [(t, d, c, l, plan(target=t, depth=d, width=3, count=c, soil='dry', length=l)) for t in ('gold', 'void', 'water', 'utility', 'corrosion') for d in (5, 30) for c in (16, 48) for l in (0, 20, 100, 400)]
    check('a length that fits is laid exactly, a longer one is covered', all(q['covered'] >= l - .01 * c - .1 for t, d, c, l, q in P if l and q['lineLen'] >= 0.25 * (c - 1) + .1), [(t, d, c, l, q['lineLen'], q['covered']) for t, d, c, l, q in P if l and q['covered'] < l - .01 * c - .1][:3])
    q = plan(target='void', depth=3, width=1, count=128, soil='dry', length=10); check('128 electrodes in 10 m: fewer electrodes, the line stays inside', q['count'] == 32 and q['lineLen'] <= 10 and '128' in q['html'], (q['count'], q['lineLen']))
    check('one line is never longer than the length written', all(q['lineLen'] <= l + .1 for t, d, c, l, q in P if l and not q['moves']))
    check('the warning stands when, and only when, the depth is not reached', all(('لا يكفي لعمق' in q['html']) == (q['reach'] < d * .995) for t, d, c, l, q in P if l and not q['moves']))
    check('without a length the plan is the one for the depth', all(q['reach'] >= d * .99 and q['moves'] == 0 and 'طول المسح:' not in q['html'] for t, d, c, l, q in P if not l))
    check('earthing and corrosion keep Wenner-Alpha', plan(target='corrosion', depth=3, width=1, count=16)['arr'] == 'wenner' == plan(target='earthing', depth=5, width=1, count=16)['arr'])
    for l in ('ar', 'en', 'de'):
        p.evaluate("l=>{setLanguage(l);openModal('ai_voice')}", l); p.wait_for_timeout(200)
        o = p.evaluate("()=>{const e=document.getElementById('aiAdvTarget');return [e.options.length,e.querySelectorAll('optgroup').length,new Set([...e.options].map(x=>x.text)).size,[...e.options].every(x=>!/undefined|^\\s/.test(x.text)&&/\\p{Extended_Pictographic}/u.test(x.text))]}"); check(f'{l}: 22 kinds of work in 4 groups', o == [22, 4, 22, True], o)
        for k in ('utility', 'seawater', 'tank'):
            p.evaluate("k=>{const s=(i,v)=>document.getElementById(i).value=v;s('aiAdvTarget',k);ERT_AI_VOICE.advisorTarget();s('aiAdvLen',200);ERT_AI_VOICE.runAdvisorForm()}", k); p.wait_for_timeout(120)
        t = p.evaluate("document.getElementById('modalBody').innerText"); check(f'{l}: no other language', l == 'ar' or not re.search('[\u0600-\u06ff]', t), re.findall('.*[\u0600-\u06ff].*', t)[:3]); check(f'{l}: no empty value', not re.search(r'undefined|NaN|null', t))
    p.evaluate("()=>{ERT_AI_VOICE.computePlan({target:'tank',depth:3,width:2,count:24,length:30});ERT_AI_VOICE.applyLastPlan()}"); q = p.evaluate("()=>[S.preset,S.count,+((S.count-1)*spM()).toFixed(1),S.targetDepthM]"); check('applying sets the work, the electrodes and the length', q[0] == 'tank' and q[1] == 24 and 29.5 <= q[2] <= 30 and q[3] == 3, q)
    check('no page error', not err, err); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
