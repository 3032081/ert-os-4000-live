from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width, height, lang in [(1440, 960, 'en'), (390, 844, 'ar')]:
        p = browser.new_page(viewport=dict(width=width, height=height), has_touch=width < 500)
        p.route('http**://**/*', lambda r: r.abort())
        p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
        def boot():
            p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
            p.evaluate("lang => {enterApp('new_gps'); setLanguage(lang)}", lang)
        boot()

        palettes = p.evaluate("Object.keys(COLOR_PALS)")
        assert len(palettes) == 14, palettes
        signatures = set()
        for palette in palettes:
            for count in (5, 12, 32, 64):
                rows = p.evaluate("""([pal,n])=>{
                    S.colorPal=pal; S.colorCfg={...S.colorCfg,count:n};
                    updateQualityBar();
                    return Array.from(document.querySelectorAll('#segBar .seg-z'), e=>{
                        const r=e.getBoundingClientRect(), s=getComputedStyle(e);
                        return [r.left,r.right,s.backgroundImage.match(/rgb\\([^)]+\\)/g),
                                s.borderLeftWidth,s.borderRightWidth];
                    })
                }""", [palette, count])
                assert len(rows) == count
                for left, right, stops, bl, br in rows:
                    assert right > left and len(stops) == 3 and bl == br == '0px'
                for a, b in zip(rows, rows[1:]):
                    assert min(abs(a[1]-b[0]),abs(a[0]-b[1])) < .1, (palette,count,a,b)
                    assert a[2][-1] == b[2][0], (palette,count,a,b)
                signatures.add(str(rows[0][2:])+str([r[2] for r in rows]))
        assert len(signatures) == 4 * (len(palettes) - 1) # Surfer and Voxler share the six colours of Rainbow.clr
        for work, rho, word in [('gold',3000,'ذهب'),('gold',1600,'كوارتز'),
                                ('mine',10,'كبريتيدات'),('void',1800,'فراغ'),('water',20,'مياه')]:
            label, titles = p.evaluate("""([w,r])=>{
                S.preset=w; S.scen=w; updateQualityBar();
                return [rhoZoneLabel(r),Array.from(document.querySelectorAll('#segBar .seg-z'),e=>e.title).join(' ')]
            }""", [work,rho])
            assert word in label and word in titles, (work,label)
        print(width, lang, '24 palettes/counts and 5 zone checks')
        p.close()
    browser.close()
