# The map takes the section as it is: every depth keeps its place and colour, and a cut of the block (3D) does not stretch or shift the 2D section
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); errs = []
    p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.wait_for_timeout(600)
    p.evaluate("selArray.value = 'full'; rebuildSurvey(true); S.scanIdx = S.readings.length; S.calOn = false; setMiniMode('2d')"); p.wait_for_timeout(300)
    PIX = "() => { const T = sectionTexture(), d = T.getContext('2d').getImageData(0, 0, T.width, T.height).data, o = []; for(const z of [.06, .12, .3, .45, .7]) for(const u of [.4, .5, .6]) o.push([z, d[(Math.round(z * T.height) * T.width + Math.round(u * T.width)) * 4 + 3], [...d.slice((Math.round(z * T.height) * T.width + Math.round(u * T.width)) * 4, (Math.round(z * T.height) * T.width + Math.round(u * T.width)) * 4 + 3)]]); return o; }"
    whole = p.evaluate(PIX)
    for cut in (.5, .2):
        p.evaluate(f"S.volSliceZ = {cut}; drawMiniSection()"); part = p.evaluate(PIX)
        for w, q in zip(whole, part):
            if max(abs(i - j) for i, j in zip(w[2], q[2])) > 30: bad.append(('moved', cut, w, q))
    far = p.evaluate("""() => { const T = sectionTexture(), x = T.getContext('2d'), o = []; const rgb = c => { const k = document.createElement('canvas').getContext('2d'); k.fillStyle = c; k.fillRect(0, 0, 1, 1); return [...k.getImageData(0, 0, 1, 1).data]; }; for(const z of [.06, .12, .2, .3]) for(const u of [.4, .5, .6]){ const a = x.getImageData(Math.round(u * T.width), Math.round(z * T.height), 1, 1).data, q = [-.02, 0, .02].flatMap(d => [-.02, 0, .02].map(e => rgb(ertColor(shownRho(u + e, z + d))))); o.push(Math.min(...q.map(b => Math.max(...[0, 1, 2].map(i => Math.abs(a[i] - b[i])))))); } return o; }""")
    if sorted(far)[len(far) // 2] > 45: bad.append(('colour of another depth', far))
    print('colour difference', far)
    if errs: bad.append(errs[:2])
    b.close()
print('failed:', bad[:6] or 'none'); raise SystemExit(bool(bad))
