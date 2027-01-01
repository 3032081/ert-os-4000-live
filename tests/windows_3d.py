"""Windows, settings pages and panels: the sign of a button stands on its ball, the words stay whole in every language."""
import pathlib, sys
from playwright.sync_api import sync_playwright
URL = 'file://' + str(pathlib.Path(__file__).resolve().parent.parent / 'index.html')
bad = []
def ok(name, c, extra=''):
    print('ok  ' if c else 'FAIL', name, '' if c else extra)
    if not c: bad.append(name)
FLAT = r"""()=>[...document.querySelectorAll('.modal .btn,#modalTitle,.modal .card-h')].filter(e=>e.offsetWidth&&e.firstChild&&e.firstChild.nodeType===3&&/^\s*[\p{Extended_Pictographic}\p{So}]\S*\s+\S/u.test(e.firstChild.data)).map(e=>e.textContent.slice(0,40))"""
WIDE = "()=>[...document.querySelectorAll('.modal .btn')].filter(e=>e.offsetWidth&&e.scrollWidth>e.clientWidth+3).map(e=>e.textContent.slice(0,40))"
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []
    p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto(URL)
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000)
    p.evaluate("enterApp('new_gps');HELP.set({on:false});S.scanIdx=S.readings.length")
    for lang in ('ar', 'en', 'de'):
        p.evaluate('l=>setLanguage(l)', lang); p.wait_for_timeout(300); flat, wide, n = [], [], 0
        for k in 'S:ctl S:maps S:lang S:ai_voice_cfg S:backup_reset S:google files tbl elecs grid g_account map_sources power ai_voice ai_report saved_pins safe'.split():
            p.evaluate("k=>k.startsWith('S:')?openSettings(k.slice(2)):openModal(k)", k); p.wait_for_timeout(200)
            flat += p.evaluate(FLAT); wide += p.evaluate(WIDE); n += p.evaluate("document.querySelectorAll('.modal .btn[data-bi]').length"); p.evaluate('closeModal(true)')
        ok(f'{lang}: signs are on balls', n > 60 and not flat, (n, flat[:5])); ok(f'{lang}: no button is cut', not wide, wide[:5])
    p.evaluate("setLanguage('ar');openModal('tbl')"); p.wait_for_timeout(200)
    ok('a text set again keeps its sign', p.evaluate("(async()=>{const a=document.getElementById('modalActionBtn');a.textContent='💾 حفظ';await new Promise(r=>setTimeout(r,50));const x=[a.dataset.bi,a.textContent];a.textContent='حفظ';await new Promise(r=>setTimeout(r,50));return x[0]==='💾'&&x[1]==='حفظ'&&!a.dataset.bi})()"))
    ok('the table shows each value in its colour', p.evaluate("new Set([...document.querySelectorAll('.rhoc')].map(e=>e.style.getPropertyValue('--rc'))).size>3"))
    p.evaluate("closeModal(true);toggleWorkGuideCard()"); p.wait_for_timeout(300)
    ok('nothing covers the head of the work card', p.evaluate("(()=>{const r=document.getElementById('wgHeadTitle').getBoundingClientRect();return !!document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.closest('.work-guide-card')})()"))
    ok('words of the guide bar stand out', p.evaluate("[[0,255,0],[0,255,255],[255,160,0],[0,0,255],[140,0,0],[255,0,0]].every(c=>{const f=v=>(v/=255)<=.03928?v/12.92:((v+.055)/1.055)**2.4,L=.2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2]),t=contrastFg(c)==='#ffffff'?1:0;return (Math.max(L,t)+.05)/(Math.min(L,t)+.05)>4})"))
    ok('no page errors', not err, err[:3])
print('failed:', bad or 'none'); sys.exit(1 if bad else 0)
