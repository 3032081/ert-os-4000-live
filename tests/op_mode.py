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
    p.evaluate("localStorage.setItem('ert_os_lock_v1',JSON.stringify({users:[{user:'m',pass:'boss-7',role:'مدير'},{user:'w',pass:'work-7',role:'مشغل'}]}))"); p.click('#modalBody [onclick*=simulation]'); p.wait_for_timeout(300); ok('leaving the operational mode asks for the password', p.evaluate("getOpMode()==='operational'&&!!document.getElementById('opModePin')")); p.fill('#opModePin', 'boss-7'); p.press('#opModePin', 'Enter'); p.wait_for_timeout(300); p.evaluate('closeModal(true)'); p.click('#btnTestBelow'); p.wait_for_timeout(300); ok('back to the simulation: the check runs', p.evaluate("getOpMode()==='simulation'&&(S.checking||S.electrodes.some(e=>e.checked))"))
    p.evaluate("()=>{closeModal(true);S.checking=false;S.scanIdx=0;S.unsaved=false;openSettings('home')}"); p.wait_for_timeout(200); ok('the mode is a plate of the settings and no bar above them', p.evaluate("()=>{const b=document.querySelector('#modalBody .hub button');return /opmode/.test(b.getAttribute('onclick'))&&!!b.querySelector('.op-now')&&!document.getElementById('btnModeSim')}"))
    p.click('#modalBody .hub button'); p.wait_for_timeout(300); p.click('#btnModeOp'); p.wait_for_timeout(300); p.fill('#opModePin', 'work-7'); p.click('#opModeGo'); p.wait_for_timeout(300); ok('the password of a worker changes nothing', p.evaluate("[getOpMode(),document.getElementById('opModePin').value].join()") == 'simulation,')
    p.fill('#opModePin', p.evaluate('faultPinNow()')); p.click('#opModeGo'); p.wait_for_timeout(300); ok('the PIN of the device changes the mode and the page stays open', p.evaluate("[getOpMode(),S.settingsPage,document.getElementById('btnModeOp').getAttribute('aria-pressed'),!!document.getElementById('opModePin')].join()") == 'operational,opmode,true,false'); p.click('#btnModeSim'); p.wait_for_timeout(200); p.click('#opModeNo'); p.wait_for_timeout(200); ok('cancel leaves it', p.evaluate("getOpMode()") == 'operational'); p.evaluate("setOpMode('simulation')")
    p.evaluate("()=>{closeModal(true);setOpMode('operational');S.electrodes.forEach(e=>e.checked=true);S.readings.slice(0,20).forEach(r=>{r.rho=77.7;r.src='BENCH_SIM'});S.scanIdx=20;S.unsaved=true;saveLastSession()}"); p.reload(); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); ok('the program opens in the simulation', p.evaluate("getOpMode()") == 'simulation')
    p.evaluate("enterApp('resume')"); p.wait_for_timeout(600); r = p.evaluate("()=>{const a=[S.scanIdx,S.readings.filter(r=>r.src).length];document.getElementById('btnRunBelow').click();return [...a,S.scanning]}"); ok('its device readings are there, and the simulation does not fill them up', r == [20, 20, False], r)
    p.evaluate("askOpMode('operational')"); p.wait_for_timeout(300); p.fill('#opModePin', p.evaluate('faultPinNow()')); p.click('#opModeGo'); p.wait_for_timeout(400); r = p.evaluate("[getOpMode(),S.scanIdx,S.readings.filter(r=>r.src&&r.rho===77.7).length]"); ok('with the password it goes on in the full operation, readings kept', r == ['operational', 20, 20], r)
    ok('readings of the bench tag count as simulated', p.evaluate("window._DRILL?DRILL.real():false") is False)
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
