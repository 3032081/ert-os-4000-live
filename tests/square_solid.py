"""The block of a square is solid from every side (no dark wall of unmeasured cells in front), for arrays whose section gets narrower with depth; CT, MR and X-ray in space are not empty."""
from playwright.sync_api import sync_playwright
import os, sys
URL = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')); bad = []
def ok(n, c, i=''): print('ok  ' if c else 'FAIL', n, '' if c else i); c or bad.append(n)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); p.on('pageerror', lambda e: bad.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto(URL); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); p.evaluate("applySplashPreset('void');enterApp('new_gps');HELP.set({on:false})")
    for a in ('pole_pole', 'wenner', 'dipole'):
        p.evaluate("""a=>{S.scanIdx=0;if(S.grid.on)gridApply('on',false);S.spacingVal=5;inpSpacing.value=5;selArray.value=a;rebuildSurvey(false);gridApply('on',true);gridApply('n',3);gridApply('w',16.8);const g=S.grid;for(let i=0;i<g.n;i++){gridGoto(i);S.electrodes.forEach(e=>e.checked=true);S.scanIdx=S.readings.length;gridSaveLine()}}""", a)
        r = p.evaluate("""()=>{const o=[];for(const ry of [-2.4,-.9,.4,1.25,2.6]){const c=document.createElement('canvas');c.width=900;c.height=500;const q={...S.grid,view:'cut',ry,rx:.5,cx:0,cy:0,cz:0,pt:null,keep:true};drawGrid3D(c.getContext('2d'),900,500,q);o.push([q._hit.length,q._hit.filter(t=>t[2]==='rgb(22,32,54)').length])}return o}""")
        ok(a + ': no unmeasured wall in front, from five sides', all(n > 100 and d == 0 for n, d in r), r)
        for m in ('ct3', 'mr3', 'xr3', 'ct', 'xr'):
            s = p.evaluate("m=>{setMiniMode(m,true);CT.tone(false);S.calOn=false;const ink=()=>{drawMiniSection();const c=miniSecCanvas,d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=0;i<d.length;i+=16)if(d[i]>22)n++;return n/(d.length/16)};S.isoOnly=true;const a=ink();S.isoOnly=false;return [ink(),a]}", m); ok(f'{a} {m}: not empty', s[0] > s[1] * (1.05 if m == 'xr3' else 1.15) if m.endswith('3') else s[0] > .2, s)
    b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
