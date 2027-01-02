# The three buttons over the drawing (square, slope, screen): at the far left edge all as wide as the longest words of them (owner, 2027-01-02, 12:15)
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--enable-webgl', '--ignore-gpu-blocklist', '--use-gl=swiftshader'])
    for w, h in ((1280, 720), (1920, 1080)):
        p = b.new_page(viewport=dict(width=w, height=h)); p.route('http**://**/*', lambda r: r.abort()); p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
        p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.wait_for_timeout(600)
        for look in ('2d', '3d'):
            for lang in ('ar', 'en', 'ru'):
                p.evaluate(f"LOOK.set('{look}'); setLanguage('{lang}')")
                for s in ('black', 'ground', 'map'):
                    p.evaluate(f"setScreen('{s}')"); p.wait_for_timeout(450)
                    r = p.evaluate("[...document.querySelectorAll('#mapQuickBar button')].map(e => { const q = e.getBoundingClientRect(); return [q.left, q.width, e.scrollWidth - e.clientWidth]; })"); W = [q[1] for q in r]; good = max(W) - min(W) < 1.5 and max(q[2] for q in r) < 2 and min(q[0] for q in r) < 16
                    print('ok  ' if good else 'FAIL', w, look, lang, s, '' if good else r)
                    if not good: bad.append((w, look, lang, s))
        p.evaluate("setLanguage('ar'); setScreen('map')"); p.wait_for_timeout(700); a = p.evaluate("[document.querySelector('.g-ctrls').getBoundingClientRect().top, mapQuickBar.getBoundingClientRect().bottom]"); print('map buttons under the row', a); bad += [] if a[0] > a[1] - 2 else [('map buttons', w, a)]
        p.close()
    b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
