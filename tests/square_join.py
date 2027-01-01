"""The 3D drawing of a square joins the lines as they are measured: python3 tests/square_join.py"""
import pathlib, sys
from playwright.sync_api import sync_playwright
bad = []
def check(n, ok, x=''):
    print('ok ' if ok else 'BAD', n, x if not ok else '')
    if not ok: bad.append(n)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e)))
    p.route('http**://**/*', lambda r: r.abort()); p.goto((pathlib.Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000)
    p.evaluate("()=>{applySplashPreset('void');enterApp('new_gps');HELP.set({on:false});gridApply('on',true);gridApply('n',4);setMiniMode('3d')}")
    end = "()=>{S.electrodes.forEach(e=>e.checked=true);S.scanIdx=S.readings.length;gridLineDone();gridRedraw()}"
    far = "()=>{const V=gridVolume();if(!V)return 0;let m=0;V.d.forEach((v,q)=>{if(!isNaN(v))m=Math.max(m,(q/(V.nx*V.nz)|0)+1)});return m/V.ny}"
    p.evaluate(end); check('one line stands alone', not p.evaluate('gridWhole()')); p.evaluate('gridSaveLine()')
    p.evaluate("S.scanIdx=5;gridRedraw()"); check('a line half way stands alone', not p.evaluate('gridWhole()'))
    p.evaluate(end); check('the second line joins before it is saved', p.evaluate('gridWhole()')); w2 = p.evaluate(far); check('it reaches the second line', .33 <= w2 <= .43, w2)
    check('the place of the second line is measured', p.evaluate("()=>{const V=gridVolume();return !isNaN(V.at(V.nx>>1,Math.floor(V.ny/3),2))}"))
    p.evaluate('gridSaveLine()'); check('it stays joined after saving', p.evaluate('gridWhole()') and p.evaluate(far) == w2)
    p.evaluate("S.scanning=true"); check('the line being measured is shown alone', not p.evaluate('gridWhole()')); p.evaluate("S.scanning=false")
    p.evaluate(end); w3 = p.evaluate(far); check('the third line makes it wider', w3 > w2, (w2, w3)); p.evaluate('gridSaveLine()')
    p.evaluate("gridShowLine(0)"); check('a pressed line stands alone', not p.evaluate('gridWhole()')); p.evaluate("gridShowAll()"); check('all lines again', p.evaluate('gridWhole()'))
    p.evaluate("gridGoto(3)"); p.evaluate(end); p.evaluate('gridSaveLine()'); check('the whole square to its edge', p.evaluate('gridWhole()') and p.evaluate(far) == 1, p.evaluate(far)); check('no page error', not err, err); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
