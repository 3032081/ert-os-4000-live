"""Words written on the drawings (map, section, block, ground) are in the language of the screen: no Arabic reaches a canvas in the other languages."""
import os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
def ok(name, good, info=''):
    print(('ok   ' if good else 'FAIL ') + name, '' if good else info)
    if not good: bad.append(name)
# stands under the wrapper of L10N, so it sees what is really written
HOOK = r"(()=>{window._ar=new Set();const P=CanvasRenderingContext2D.prototype,f=P.fillText;P.fillText=function(t){if(!['ar','fa','ur'].includes(document.documentElement.lang)&&/[\u0600-\u06ff]/.test(t))window._ar.add((this.canvas.id||'-')+': '+t);return f.apply(this,arguments)}})()"
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.add_init_script(HOOK); p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto('file://' + ROOT + '/index.html')
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); p.evaluate("()=>{setLanguage('en');enterApp('new_gps');HELP.set({on:false})}"); p.wait_for_timeout(1500)
    for l in ('en', 'fr', 'es', 'de', 'tr', 'ru', 'zh', 'ja', 'ko', 'pt', 'it', 'nl', 'pl', 'id', 'uk', 'vi'):
        p.evaluate("l=>{setLanguage(l);_ar.clear()}", l)
        for sc in ('gold_void', 'void', 'water'):
            for n in ('0', 'S.readings.length'):
                for m in ('2d', '3d', 'ct', 'ct3'): p.evaluate("([s,n,m])=>{S.scen=s;S.scanIdx=n==='0'?0:S.readings.length;setMiniMode(m);drawMiniSection();drawGeoDepthOverlay()}", [sc, n, m])
        ok(l + ': drawings', not p.evaluate("_ar.size"), p.evaluate("[..._ar].slice(0,5)"))
        t = p.evaluate("['عرق/فراغ','موصل','فراغ','مياه','مقاومة أعلى من الجوار','مقاومة أقل من الجوار'].map(w=>L10N.txt(w+' ≈ 13.2m'))"); ok(l + ': name and depth of a target', all('13.2' in x and not any('\u0600' <= c <= '\u06ff' for c in x) for x in t), t)
    ok('no page errors', not err, err[:2]); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
