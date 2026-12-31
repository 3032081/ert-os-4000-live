# The margins of the section and of the 3D block are divided in whole metres, with a number at every metre where there is room
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); errs = []
    p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.wait_for_timeout(700)
    s = p.evaluate("metreScale(14.3, 260, 15)"); ok('every metre has a stroke and a number', s['ticks'] == list(range(15)) and s['nums'] == [*range(14), 14.3], s)
    s = p.evaluate("metreScale(153.75, 1230, 25)"); ok('a long line: a stroke at every metre, numbers every 5', len(s['ticks']) == 154 and s['nums'][:3] == [0, 5, 10] and s['nums'][-1] == 153.75, s['nums'])
    s = p.evaluate("metreScale(1000, 500, 25)"); ok('strokes are never closer than they can be seen', 500 / len(s['ticks']) >= 2.5 and all(v % 1 == 0 for v in s['nums']), len(s['ticks']))
    s = p.evaluate("metreScale(1.5, 600, 25)"); ok('a very short line: parts of a metre', s['nums'][1] < 1, s)
    NUM = """() => { const T = [], f = CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText = function(t, x, y, ...a){ if(this.canvas.id === 'miniSecCanvas') T.push([String(t), x, y, this.measureText(t).width]); return f.call(this, t, x, y, ...a); }; drawMiniSection(); CanvasRenderingContext2D.prototype.fillText = f; return T; }"""
    for sp in (1, 4.96, 10):
        p.evaluate("v => { S.unit = 'm'; S.spacingVal = v; rebuildSurvey(false); S.scanIdx = S.readings.length; setMiniMode('2d'); setMiniHeightPct(55); }", sp); p.wait_for_timeout(300); T = p.evaluate(NUM)
        top = sorted([t for t in T if t[0].rstrip('m م').replace('.', '').isdigit() and abs(t[2] - T[[x[0] for x in T].index('5')][2]) < 1], key=lambda t: t[1]) if any(x[0] == '5' for x in T) else []
        ok(f'spacing {sp}: numbers along the line do not touch', len(top) > 5 and all(q[1] - o[1] >= (q[3] + o[3]) / 2 - 1 for o, q in zip(top, top[1:])), top[:4])
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
