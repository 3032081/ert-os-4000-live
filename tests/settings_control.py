# The Control page of the settings changes the survey itself and shows its present values
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768))
    p.route('http**://**/*', lambda r: r.abort())
    p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.evaluate("openSettings('ctl')"); p.wait_for_timeout(300)
    m = p.locator('#modalBody')
    dead = p.evaluate("[...document.querySelectorAll('#modalBody .set-ctl input,#modalBody .set-ctl select')].filter(e=>!e.id&&!e.dataset.sync).map(e=>e.outerHTML.slice(0,90))")
    if dead: bad.append(('works on nothing', dead))
    if float(m.locator('[data-sync=inpSpacing]').first.input_value()) != p.evaluate('S.spacingVal'): bad.append('spacing shown')
    for sync, val, want in [('selCount', '32', 'S.count===32'), ('selArray', 'dipole', "S.arr==='dipole'"), ('inpTargetDepth', '12', 'S.targetDepthM===12'), ('inpSpacing', '5', 'S.spacingVal===5'), ('inpTon', '500', 'S.tonMs===500'), ('selStacks', '4', 'S.stacks===4')]:
        e = m.locator(f'[data-sync={sync}]').first
        if sync.startswith('sel'): e.select_option(val)
        else: e.fill(val); e.press('Tab')
        ok = p.evaluate(want); print('ok  ' if ok else 'FAIL', sync)
        if not ok: bad.append(sync)
    b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
