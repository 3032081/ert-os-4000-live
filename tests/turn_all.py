# Every model turned all round, with every colour system: no error, no word upside down, cut off or on top of another (owner, 2027-01-02, 15:10)
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
JS = r"""
window.SW = {
 rec(c, f){ const C = CanvasRenderingContext2D.prototype, T = [], a = C.fillText, me = this; C.fillText = function(t, x, y, m){ if(this.canvas === c){ const M = this.getTransform(), s = typeof L10N !== 'undefined' ? L10N.txt(String(t)) : String(t), w = Math.min(m || 1e9, this.measureText(s).width), sz = +(/([\d.]+)px/.exec(this.font) || [0, 10])[1], al = this.textAlign, x0 = al === 'center' ? x - w / 2 : al === 'right' || al === 'end' && this.direction !== 'rtl' ? x - w : x, b = this.textBaseline === 'middle' ? y + sz * .36 : y, p = new DOMPoint(x0, b - sz * .74).matrixTransform(M), q = new DOMPoint(x0 + w, b + sz * .1).matrixTransform(M); T.push({ t:s, x0:Math.min(p.x, q.x), x1:Math.max(p.x, q.x), y0:Math.min(p.y, q.y), y1:Math.max(p.y, q.y), flip:M.a < 0 }); } return a.apply(this, arguments); };
   let e = null; try{ f(); }catch(x){ e = String(x.stack || x).slice(0, 300); } finally{ C.fillText = a; } return { T, e }; },
 judge(c, R){ const o = [], W = c.width, H = c.height, last = new Map(); R.T.forEach(t => { if(t.t.trim()) last.set(t.t + '|' + Math.round(t.x0) + '|' + Math.round(t.y0), t); }); const L = [...last.values()]; if(R.e) o.push('ERR ' + R.e);
   L.forEach(t => { if(t.flip) o.push('MIRROR ' + t.t); if(t.x0 < -2 || t.x1 > W + 2 || t.y0 < -2 || t.y1 > H + 2) o.push('CUT ' + t.t + ' ' + [t.x0, t.y0, t.x1, t.y1, W, H].map(Math.round)); });
   for(let i = 0; i < L.length; i++) for(let j = 0; j < i; j++){ const a = L[i], b = L[j], w = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0), h = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0); if(w > 3 && h > 3 && a.t !== b.t) o.push('OVER ' + b.t + ' ✕ ' + a.t); }
   return o; },
 cv(w, h){ const c = document.createElement('canvas'); c.style.cssText = `position:fixed;left:0;top:0;width:${w}px;height:${h}px;z-index:-1`; document.body.append(c); return c; }
};"""
ONE = "S.grid.on=false;selArray.value='dipole';S.spacingVal=5;rebuildSurvey(true);S.scanIdx=S.readings.length;S.electrodes.forEach(e=>e.checked=true);"
SQ = "selArray.value='dipole';S.spacingVal=5;S.grid.on=true;S.grid.n=5;rebuildSurvey(true);for(let i=0;i<5;i++){gridGoto(i);S.electrodes.forEach(e=>e.checked=true);S.scanIdx=S.readings.length;gridSaveLine();}gridGoto(1);S.grid.show='all';"
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--enable-webgl', '--ignore-gpu-blocklist', '--use-gl=swiftshader']); p = b.new_page(viewport=dict(width=1366, height=900)); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri()); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.evaluate(JS); p.evaluate("HELP.set({on:false})")
    for nm, st in (('one line', ONE), ('all lines', SQ)):
        p.evaluate("()=>{" + st + "S.calOn=true;S.calX=.6;S.calZ=.35}")
        r = p.evaluate("""() => { const o = []; for(const [W, H] of [[760, 420], [1180, 150]]) for(const m of ['3d', 'ct3', 'mr3', 'xr3']) for(const a of [-3, -2.2, -1.5, -.7, 0, .7, 1.5, 2.2]) for(const rx of [.12, .5, 1.2]){ const c = SW.cv(W, H); S.miniMode = m; S.rotY = a; S.rotX = rx; CT.turnTo(a, rx); const R = SW.rec(c, () => m === '3d' ? draw3DOn(c, H > 300) : CT.draw3(c, H > 300, m)); SW.judge(c, R).filter(q => !/المقاومة|X:/.test(q)).forEach(q => o.push([m, W, a, rx, q].join(' '))); c.remove(); } return o; }"""); ok(nm + ': all sides of the block, CT, MR and X-ray', not r, (len(r), r[:3]))
        r = p.evaluate("""() => { const o = [], was = S.colorPal; for(const k in COLOR_PALS){ COLOR_UI.setPal(k); const c = SW.cv(760, 420); S.miniMode = '3d'; S.rotY = -.6; S.rotX = .5; const R = SW.rec(c, () => draw3DOn(c, true)); SW.judge(c, R).filter(q => !/المقاومة|X:/.test(q)).forEach(q => o.push(k + ' ' + q)); if([20, 300, 5000].some(v => ertColorRgb(v).some(isNaN))) o.push(k + ' NaN'); c.remove(); } COLOR_UI.setPal(was); return o; }"""); ok(nm + ': every colour system', not r, r[:3])
    r = p.evaluate("""() => { S.miniMode = '3d'; S.rotY = 0; S.rotX = .5; const c = SW.cv(760, 420); draw3DOn(c, true); const Q = c._hit, mid = l => { const q = Q.filter(f => Math.abs(f[4][1] - l) < .12 && f[4][2] < .05); return q.reduce((t, f) => t + f[1][0][1], 0) / q.length; }; const r = [mid(.05), mid(.95)]; c.remove(); return r; }"""); ok('line 2 lies to the right of line 1, as on the map: with electrode 1 at the left the last line is in front', r[1] > r[0] + 20, r)
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
