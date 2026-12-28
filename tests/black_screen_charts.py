"""Independent review of the black-screen charts after resizing, issue 1 item 51."""
from pathlib import Path
from playwright.sync_api import sync_playwright

app = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for lang in ('ar', 'en'):
        p = browser.new_page(viewport={'width':390,'height':844},has_touch=True)
        p.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
        p.goto(app)
        p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'",timeout=60000)
        assert p.locator('#bootPct').text_content().strip()=='100%'
        p.evaluate("l=>{enterApp('new_gps'); HELP.set({on:false}); setLanguage(l); S.mapDisabled=true; applyMapEnabledState()}",lang)
        for w,h in [(390,844),(1280,720),(360,800)]:
            p.set_viewport_size({'width':w,'height':h})
            p.wait_for_function("document.body.classList.contains('map-off')")
            p.wait_for_timeout(700)
            for key in ('fvInj','fvRead'):
                chart = p.locator('#'+key)
                box = chart.bounding_box()
                print(lang,w,key,box,flush=True)
                assert box and box['width']>0 and box['height']>0
                assert chart.evaluate("""c=>{
                    let r=c.getBoundingClientRect();
                    const x=r.left+r.width/2,y=r.top+r.height/2;
                    return x>=0 && x<innerWidth && y>=0 && y<innerHeight &&
                        getComputedStyle(c).visibility==='visible' && c.width>0 && c.height>0;
                }""")
        p.close()
    browser.close()
