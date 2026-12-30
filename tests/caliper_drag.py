"""Run with python tests/caliper_drag.py using Playwright and local Chromium."""
from pathlib import Path

from playwright.sync_api import sync_playwright

INDEX = Path(__file__).resolve().parents[1] / 'index.html'


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={'width': 1600, 'height': 1000}, offline=True)
        page.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file:') else route.abort())
        page.set_default_timeout(15000)
        errors = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.goto(INDEX.as_uri(), wait_until='domcontentloaded')
        page.wait_for_function("typeof enterApp === 'function' && typeof map !== 'undefined' && !!map")
        page.evaluate("enterApp('new_gps')")
        page.wait_for_function('_entered')
        page.evaluate('setMiniHeightPct(60)')
        for lang in ('ar', 'en'):
            page.evaluate('lang => setLanguage(lang)', lang)
            for mode in ('3d', '2d'):
                check(page, lang, mode)
        assert not errors, errors
        browser.close()


# Observe the app's own painting operations and text metrics on the visible canvas.
PROBE = """c => {
    const ctx = c.getContext('2d');
    const out = {lines:[], strokes:[]};
    for (const key of ['strokeRect','fillText','stroke']) {
        const original = ctx[key];
        ctx[key] = function(...args) {
            const [t,x,y,h] = args;
            if(key==='strokeRect' && h===38) out.box=args;
            if(key==='stroke') out.strokes.push(this.strokeStyle.replaceAll(' ',''));
            if(key==='fillText' && out.box && out.lines.length<2) {
                const m=this.measureText(t);
                out.lines.push({t,x,left:x-m.actualBoundingBoxLeft,right:x+m.actualBoundingBoxRight,
                    top:y-m.actualBoundingBoxAscent,bottom:y+m.actualBoundingBoxDescent});
            }
            return original.apply(this,args);
        };
        out[key]=original;
    }
    try { drawMiniSection(); }
    finally { for(const k of ['strokeRect','fillText','stroke']) {ctx[k]=out[k];delete out[k]} }
    const rho=shownRho(S.calX,S.calZ);
    return {...out, value: rhoTx(rho,1), zone:rhoZoneLabel(rho), dir:getComputedStyle(c).direction};
}"""

POSITION = """(c, goal) => {
    const r=c.getBoundingClientRect();
    let [x,z]=goal || [S.calX,S.calZ];
    if(S.flipLR) x=1-x;
    if(S.miniMode==='2d') {
        const p=c._plot;
        return [r.x+p.pl+x*p.gw,r.y+p.pt+z*p.gh];
    }
    const {p00:a,p10:b,p01:d}=c._calProj;
    if(!goal) return [r.x+c._calPt.x,r.y+c._calPt.y];
    return ['x','y'].map(k=>r[k]+a[k]+x*(b[k]-a[k])+z*(d[k]-a[k]));
}"""


def check(page, lang, mode):
    canvas = page.locator('#miniSecCanvas')
    page.evaluate('m => setMiniMode(m)', mode)
    if not page.evaluate('S.calOn'):
        page.click('#ms-cal')
    page.evaluate('drawMiniSection()')
    start = page.evaluate('[S.calX,S.calZ]')
    page.click('#miniSec [onclick="setCalStart()"]')
    goal = [0.29, 0.71] if mode == '3d' else [0.76, 0.36]
    page.mouse.move(*canvas.evaluate(POSITION, None))
    page.mouse.down()
    target = canvas.evaluate(POSITION, goal)
    page.mouse.move(*target, steps=6)
    page.mouse.up()
    end = page.evaluate('[S.calX,S.calZ]')
    assert all(abs(a-b)<0.025 for a,b in zip(end,goal)), (lang,mode,start,end,goal)
    # Refresh the hover label after releasing the pointer in 2D.
    page.mouse.move(target[0]+2,target[1])
    page.mouse.move(*target)
    report = canvas.evaluate(PROBE)
    assert report['dir'] == ('rtl' if lang=='ar' else 'ltr'), report['dir']
    assert len(report['lines']) == 2, report['lines']
    first, second = report['lines']
    assert all(str(s) in first['t'] for s in ('Ω',report['value'],report['zone'])) and report['zone'], report['lines']
    assert 'X:' in second['t'] and 'Z:' in second['t'], second
    x,y,w,h = report['box']
    for line in report['lines']:
        assert abs(line['x']-x-w/2)<1 and x<=line['left']<line['right']<=x+w, (line,report['box'])
        assert y<=line['top']<line['bottom']<=y+h, (line,report['box'])
    page.click('#miniSec [onclick="setCalEnd()"]')
    assert page.evaluate('[S.calX1,S.calZ1,S.calX2,S.calZ2]') == start+end
    colors = (['rgba(74,222,128,0.95)','rgba(244,63,94,0.95)'] if mode=='3d'
              else ['#22c55e','#f43f5e'])
    strokes = canvas.evaluate(PROBE)['strokes']
    assert all(color in strokes for color in colors), set(strokes)
    clear = page.locator('#miniSec [onclick="clearCalRange()"]')
    clear.click()
    assert page.evaluate('S.calOn && [S.calX1,S.calZ1,S.calX2,S.calZ2].every(x=>x===null)')
    after = canvas.evaluate(PROBE)['strokes']
    assert all(after.count(c)<strokes.count(c) for c in colors)
    clear.click()
    assert page.evaluate("!S.calOn && !document.querySelector('#ms-cal').classList.contains('on')")
    hidden = canvas.evaluate(PROBE)['strokes']
    cross = 'rgba(56,189,248,0.9)' if mode=='3d' else '#38bdf8'
    assert hidden.count(cross)<after.count(cross)
    print('PASS',lang,mode,first['t'],second['t'])


if __name__ == '__main__':
    main()
