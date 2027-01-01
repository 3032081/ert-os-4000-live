# Changing between simulation and operation never erases a survey; the Clear button of the serial window is whole
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.route('http**://**/*', lambda r: r.abort())
    p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered')
    ok('Clear button', p.evaluate("[...document.querySelectorAll('#mcuSerialHud button')].some(b=>b.textContent.trim()==='Clear')"))
    r = p.evaluate("()=>{S.scanIdx=S.readings.length; S.unsaved=true; setOpMode('simulation'); return [S.scanIdx,S.readings.length,S.unsaved]}")
    ok('pressing the present mode keeps a finished survey', r[0] == r[1] and r[2], r)
    r = p.evaluate("()=>{S.scanIdx=20; setOpMode('operational'); return [S.scanIdx,getOpMode()]}")
    ok('an unfinished survey is not touched', r == [20, 'simulation'], r)
    r = p.evaluate("""()=>{S.scanIdx=0; S.unsaved=false; setOpMode('operational'); const m=getOpMode(); S.readings.forEach(r=>{r.rho=77.7; r.src='BENCH_SIM'}); S.scanIdx=S.readings.length; S.unsaved=true; saveLastSession();
      const n=getSavedFiles().length; setOpMode('simulation'); return [m,getOpMode(),S.scanIdx,S.readings.some(r=>r.src||r.rho===77.7),getSavedFiles().length-n]}""")
    ok('device readings leave the simulation, after a copy', r == ['operational', 'simulation', 0, False, 1], r)
    r = p.evaluate("()=>{const t={}; SET_NAV.forEach(x=>{openSettings(x[0]); const k=modalTitle.innerText; (t[k]=t[k]||[]).push(x[0])}); return Object.values(t).filter(a=>a.length>1)}")
    ok('every settings page has its own title', not r, r)
    p.evaluate("closeModal(true);S.scanIdx=0;S.unsaved=false;setOpMode('operational')")
    for q in ('#btnTestBelow', '#btnRunBelow', '#fieldActionBar [onclick^=fixPoor]'):
        p.evaluate("closeModal(true);S.electrodes.forEach(e=>e.checked=false)"); p.click(q); p.wait_for_timeout(400); r = p.evaluate("(()=>{const m=document.querySelector('#modalBg .modal').getBoundingClientRect();return [S.openModalId,S.checking,S.scanning,S.electrodes.some(e=>e.checked),Math.abs(m.left+m.width/2-innerWidth/2)<4,modalTitle.innerText]})()"); ok(q + ': no device, no simulation in its place, a window in the middle', r[:5] == ['noconn', False, False, False, True], r)
        if q == '#btnTestBelow': p.screenshot(path='/tmp/noconn.png')
    p.click('#modalBody [onclick*=simulation]'); p.wait_for_timeout(300); p.click('#btnTestBelow'); p.wait_for_timeout(300); ok('back to the simulation: the check runs', p.evaluate("getOpMode()==='simulation'&&(S.checking||S.electrodes.some(e=>e.checked))"))
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
