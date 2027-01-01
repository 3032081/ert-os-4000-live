"""Each look has its own colours (owner, 2027-01-01): in the 3D look every button is blue, no yellow, green, red or purple one; in the 2D look they have their own colours. Changing the look and back leaves nothing of the other."""
import colorsys, pathlib, re, sys
from playwright.sync_api import sync_playwright
URL = 'file://' + str(pathlib.Path(__file__).resolve().parent.parent / 'index.html'); bad = []
def ok(name, c, extra=''):
    print('ok  ' if c else 'FAIL', name, '' if c else str(extra)[:600])
    if not c: bad.append(name)
J = r"""()=>[...document.querySelectorAll('button,.btn,select,summary')].filter(e=>{const r=e.getBoundingClientRect();return r.width>8&&!e.matches('.b3,.hdr-orb,.g-btn,#btnCloseApp,#btnWinPower,#btnCloseSplash')&&!e.closest('.hub,footer')}).map(e=>{const c=getComputedStyle(e);return [(e.textContent||e.id).trim().slice(0,20),c.backgroundImage+' '+c.backgroundColor,c.color]})"""
def other(t):  # a strong colour that is not blue
    for m in re.finditer(r'rgba?\(([^)]*)\)', t):
        v = [float(x) for x in re.split(r'[ ,/]+', m[1].strip()) if x]
        if len(v) > 3 and v[3] < .5: continue
        h, l, s = colorsys.rgb_to_hls(*[x / 255 for x in v[:3]])
        if s > .45 and .15 < l < .92 and not .5 <= h <= .68: return m[0]
KEYS = 'soil ai_voice S:ctl S:maps S:lang S:screen S:sound S:ai_voice_cfg S:lock S:backup_reset S:arrays S:topo S:google S:time mcu power files tbl elecs grid g_account map_sources save_pin safe update manual workTypes ai_report tomo'.split()
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto(URL)
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); first = [q for q in p.evaluate(J) if other(q[1])]; ok('3D: opening screen', not first, first[:4])
    p.evaluate("enterApp('new_gps');HELP.set({on:false});S.scanIdx=S.readings.length"); p.wait_for_timeout(400)
    def walk():
        o, all_ = [], {}
        def take(k):
            for q in p.evaluate(J): all_[k + q[0]] = q[1]; o.append((k, q[0], other(q[1]), q[2])) if other(q[1]) else None
        take('main')
        for k in KEYS: p.evaluate("k=>k.startsWith('S:')?openSettings(k.slice(2)):openModal(k)", k); p.wait_for_timeout(170); take(k); p.evaluate('closeModal(true)')
        for d in ('lineToolsBody', 'arrGuideBody', 'gwSoilBody'): p.evaluate("d=>dockOpen(d,true)", d); p.wait_for_timeout(200); take(d); p.evaluate("d=>dockOpen(d,false)", d)
        p.evaluate("toggleDrawer(false)"); p.wait_for_timeout(300); take('drawer'); p.evaluate("toggleDrawer(true)"); return o, all_
    o, a = walk(); ok('3D: every button is blue, in every page', len(a) > 200 and not o, (len(a), o[:6]))
    p.evaluate("openSettings('ctl')"); p.wait_for_timeout(300); N = "document.querySelectorAll('.modal [data-bi]').length"; n0 = p.evaluate(N); p.evaluate("LOOK.set('2d');LOOK.set('3d')"); p.wait_for_timeout(300); ok('the signs stay after a change of the look', n0 > 30 and p.evaluate(N) == n0, (n0, p.evaluate(N))); p.evaluate('closeModal(true)')
    p.evaluate("LOOK.set('2d')"); p.wait_for_timeout(400); o2, _ = walk(); n = {q[2] for q in o2}; ok('2D: its own colours are there', len(o2) > 40 and len(n) > 3, (len(o2), list(n)[:6]))
    p.evaluate("LOOK.set('3d')"); p.wait_for_timeout(400); o3, _ = walk(); ok('back to 3D: blue again', not o3, o3[:6]); ok('no page errors', not err, err[:3]); b.close()
print('failed:', bad or 'none'); sys.exit(1 if bad else 0)
