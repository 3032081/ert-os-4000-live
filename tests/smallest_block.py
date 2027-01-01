"""Smallest block that starts to show (MINB) against the sphere formula and the forward model, and its card and book: python3 tests/smallest_block.py"""
import pathlib, sys
from playwright.sync_api import sync_playwright
bad = []
def check(n, ok, x=''):
    print('ok ' if ok else 'BAD', n, x)
    if not ok: bad.append(n)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e)))
    p.route('http**://**/*', lambda r: r.abort()); p.goto((pathlib.Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000)
    p.evaluate("()=>{applySplashPreset('gold');enterApp('new_gps');HELP.set({on:false})}"); p.wait_for_timeout(600)
    c = p.evaluate("[1,2].map(t=>Math.max(...MINB.changes('dipole',16,{t,w:1,kind:'air',c:7.5}).map(Math.abs)))"); check('cube = sphere of the same volume', all(abs(x / (y * 6 / 3.14159) - 1) < .08 for x, y in zip(c, (3.5, .8))), c)
    # the change goes with the square of the width: .7 to 1.16 in the change is within 16% in the size
    for kind, r, lo, hi in (('air', 1e8, .7, 1.16), ('high', 1000, .7, 1.16), ('low', 10, .6, 1.05)):
        for k in ('dipole', 'schlum', 'pole_pole'):
            x = p.evaluate("""([kind,r,k])=>{const t=2,w=MINB.width(k,16,t,kind,true)[0],Q=arrayQuads(k,16).map(q=>[q.a,q.b,q.m,q.n]),s=a=>a.map(Math.abs).sort((x,y)=>y-x)[2],v=FWD.apparent((x,z)=>Math.abs(x-7.5)<w/2&&z>t&&z<t+w?r:100,16,Q,8).map(x=>x-100),m=MINB.changes(k,16,{t,w,l:4*(t+w/2),kind,long:true,c:7.5});return [w,s(m),s(v)]}""", [kind, r, k])
            check(f'long body, {kind}, {k}: against the forward model', lo < x[1] / x[2] < hi, [round(v, 2) for v in x])
    R = p.evaluate("()=>MINB.depths().map(z=>['air','high','low'].map(k=>[MINB.size(z,k),MINB.size(z,k,true)]))")
    check('deeper needs larger; a long body may be thinner; the volume is the product', all(x and y and y['w'] < x['w'] and abs(x['l'] * x['w'] * x['h'] - x['v']) < 1e-6 and abs(y['l'] * y['w'] * y['h'] - y['v']) < 1e-6 for d in R for x, y in d) and all(R[i + 1][k][0]['w'] > R[i][k][0]['w'] for i in range(len(R) - 1) for k in range(3)))
    a = p.evaluate("()=>{const d=effDepth()/2,o=MINB.size(d,'high').w;gridApply('on',true);const q=MINB.size(d,'high');gridApply('on',false);return [o,q&&q.w]}"); check('a square: between two lines the block must be larger', a[1] is None or a[1] > a[0], a)
    t = p.evaluate("()=>{S.count=128;const t=performance.now();MINB.card();const r=performance.now()-t;S.count=16;return r}"); check('128 electrodes in time', t < 4000, round(t))
    for l in ('ar', 'en'):
        p.evaluate("l=>{setLanguage(l);document.getElementById('workGuideCard').classList.remove('min','cp-collapsed');updateWorkGuideCard()}", l); p.wait_for_timeout(400)
        q = p.evaluate("()=>{const e=document.getElementById('wgMinb'),c=document.getElementById('workGuideCard').getBoundingClientRect();return [e.innerText,[...e.querySelectorAll('.mb-r')].every(r=>{const k=r.getBoundingClientRect();return k.left>=c.left&&k.right<=c.right&&r.scrollWidth<=r.clientWidth+1})]}"); check(f'{l}: card', q[0].count('×') == 8 and q[1] and (l == 'ar') == any('\u0600' < ch < '\u06ff' for ch in q[0]), q[0].replace('\n', ' '))
        p.evaluate("MINB.book()"); p.wait_for_timeout(500); q = p.evaluate("()=>{const f=document.getElementById('minbFig'),r=f&&f.getBoundingClientRect();return [!!f&&r.top<innerHeight&&r.bottom>0,f?f.querySelectorAll('path').length:0,document.getElementById('libDocBody').innerText.includes('undefined')||document.getElementById('libDocBody').innerText.includes('NaN')]}"); check(f'{l}: the button opens the drawing in the book', q[0] and q[1] >= 12 and not q[2], q); p.evaluate("closeModal(true)")
    check('no page error', not err, err); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
