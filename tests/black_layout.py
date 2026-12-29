from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.route("http**://**/*", lambda route: route.abort())
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    page.evaluate("enterApp('new_gps')")
    measure="""() => {
        const rect=s=>{
            const e=document.querySelector(s), r=e.getBoundingClientRect();
            if(!e.checkVisibility({opacityProperty:true,visibilityProperty:true})||!r.width||!r.height||
               r.right<=0||r.left>=innerWidth||r.bottom<=0||r.top>=innerHeight) throw Error('hidden '+s);
            return [r.x,r.y,r.width,r.height];
        };
        return {frames:['.map-wrap','#mapOff'].map(rect),
                plots:['#fvInj','#fvRead'].map(rect),
                grips:['#btnLineToolsToggle','#btnTaskbarBelow','#btnArrGuide','#drawerEdgeBtn'].map(s=>rect(s).slice(2).sort((a,b)=>a-b))};
    }"""
    for w,h in [(390,844),(1280,800)]:
        page.set_viewport_size({"width":w,"height":h})
        for lang in ["ar","en"]:
            page.evaluate("l=>{setLanguage(l);S.mapDisabled=true;applyMapEnabledState()}",lang)
            base=None
            for closed,mini in [(True,True),(False,True),(False,False),(True,False),(True,True)]:
                page.evaluate("([c,m])=>{toggleDrawer(c);toggleFloatHud(m)}",[closed,mini])
                page.wait_for_timeout(750)
                ctx=(w,lang,closed,mini)
                assert page.evaluate("document.body.classList.contains('map-off')")
                assert page.evaluate("[document.getElementById('drawer').classList.contains('closed'),document.getElementById('floatBot').classList.contains('min')]")==[closed,mini],ctx
                snap=page.evaluate(measure)
                for dim in zip(*snap['grips']):
                    assert max(dim)-min(dim)<=1,(ctx,snap)
                if base is None:
                    base=snap['frames']
                for a,b in zip(base,snap['frames']):
                    assert all(abs(x-y)<=1 for x,y in zip(a,b)),(ctx,base,snap)
    browser.close()
