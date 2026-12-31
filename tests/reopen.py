# The program opens again after a survey was left on the screen
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--enable-webgl', '--ignore-gpu-blocklist', '--use-gl=swiftshader']); c = b.new_context(viewport=dict(width=1366, height=768))
    for m in ('new_gps', '2d', '3d'):
        p = c.new_page(); p.on('pageerror', lambda e: bad.append((m, str(e)[:200]))); p.route('http**://**/*', lambda r: r.abort()); p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
        p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
        p.evaluate("m => enterApp(m === 'new_gps' ? m : 'resume')", m); p.wait_for_function('_entered'); p.wait_for_timeout(500)
        if m != 'new_gps' and p.evaluate('S.scanIdx') < 20: bad.append((m, 'readings lost'))
        p.evaluate("m => { S.scanIdx = 40; S.calX1 = .3; S.calZ1 = .2; setMiniMode(m === '2d' ? '3d' : '2d'); saveLastSession(); }", m); p.close()
    b.close()
print('failed:', bad[:5] or 'none'); raise SystemExit(bool(bad))
