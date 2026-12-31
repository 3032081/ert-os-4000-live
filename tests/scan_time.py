# The survey takes the time of its pulses in every view, also on a slow computer, and each survey counts from zero
import time
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); p.route('http**://**/*', lambda r: r.abort())
    p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered')
    p.context.new_cdp_session(p).send('Emulation.setCPUThrottlingRate', {'rate': 6})
    for mode in ['2d', '3d']:
        p.evaluate("m => { selArray.value = 'wenner'; rebuildSurvey(false); setMiniMode(m); S.simSpeed = 20; S.electrodes.forEach(e => { e.checked = true; e.rc = 1; }); startSurveyScan(); }", mode)
        t = time.time(); p.wait_for_function('!S.scanning && S.scanIdx >= S.readings.length', timeout=120000); s = time.time() - t
        want, shown = p.evaluate('[S.readings.length * 3 * S.tonMs * S.stacks / 20000, S.scanElapsedMs / 1000]')
        good = s < want * 1.3 + 1 and abs(shown - s) < 2; print('ok  ' if good else 'FAIL', mode, round(s, 1), round(want, 1), round(shown, 1))
        if not good: bad.append(mode)
    b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
