"""Signs of the kinds of work and of the survey methods, on plates of the size of the settings: python3 tests/work_icons.py"""
import pathlib, sys
from playwright.sync_api import sync_playwright
bad = []
def check(n, ok, x=''):
    print('ok ' if ok else 'BAD', n, x if not ok else '')
    if not ok: bad.append(n)
Q = """m=>{openModal(m);const b=[...document.querySelectorAll(m==='workTypes'?'#modalBody [data-work]':'#modalBody [data-method]')],M=document.getElementById('modalBody');const z=b.map(e=>{const s=e.querySelector('.ih-i'),v=s&&s.querySelector('svg'),r=s&&s.getBoundingClientRect(),w=v&&v.getBoundingClientRect(),t=e.querySelector('strong');return [e.dataset.work||e.dataset.method,!!v,r?Math.round(s.offsetWidth):0,w?Math.abs(w.left+w.right-r.left-r.right)/2:99,t.scrollWidth<=t.clientWidth+1]});return [z,M.scrollWidth<=M.clientWidth+1,new Set(b.map(e=>e.querySelector('svg')?.innerHTML)).size]}"""
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for w, h in ((1280, 720), (1536, 730), (390, 844)):
        p = b.new_page(viewport=dict(width=w, height=h)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto((pathlib.Path(__file__).resolve().parents[1] / 'index.html').as_uri())
        p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); p.evaluate("()=>{applySplashPreset('gold');enterApp('new_gps');HELP.set({on:false});LOOK.set('3d')}")
        for l in ('ar', 'en', 'de'):
            p.evaluate("l=>setLanguage(l)", l); p.evaluate("openSettings('hub')" if False else "openModal('settings')"); p.wait_for_timeout(150); hub = p.evaluate("()=>{const e=document.querySelector('.hub-3d button>span');return e?e.offsetWidth:0}")
            for m, n in (('surveyMethods', 10), ('workTypes', 22)):
                z, fit, kinds = p.evaluate(Q, m); tag = f'{w} {l} {m}'
                check(tag + ': a sign for each', len(z) == n == kinds and all(q[1] for q in z), (len(z), kinds)); check(tag + ': size of the settings, in the middle', all(hub and abs(q[2] - hub) <= 1 and q[3] < 2 for q in z), (hub, z[0])); check(tag + ': names and window fit', fit and all(q[4] for q in z), [q for q in z if not q[4]][:3])
            p.evaluate("closeModal(true)")
        for pg in ('home', 'tools'):
            n = p.evaluate("k=>{openSettings(k);return [...document.querySelectorAll('#modalBody .hub button')].filter(b=>!b.querySelector('span svg')).map(b=>b.innerText.trim())}", pg); check(f'{w} {pg}: every plate has a drawing of the program', not n, n)
        n = p.evaluate("()=>SET_NAV.filter(q=>!icoOf(q[0],q[1]).startsWith('<svg')).map(q=>q[0])"); check(f'{w}: and every line of the side list', not n, n)
        n = p.evaluate("()=>{openSettings('home');const e=getComputedStyle(document.getElementById('modalTitle'),'::before');return [e.content,/svg/.test(e.backgroundImage)]}"); check(f'{w}: the sign of a title is a drawing too', n == ['""', True], n)
        check(f'{w}: no page error', not err, err); p.close()
    b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
