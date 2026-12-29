from pathlib import Path
from playwright.sync_api import sync_playwright

keys = ["applySplashPreset('gold'","applySplashPreset('void'","applySplashPreset('water'","applySplashPreset('mine'"]
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.route("http**://**/*", lambda route: route.abort())
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    page.evaluate("enterApp('new_gps')")
    for w,h in [(390,844),(1280,720)]:
        page.set_viewport_size({"width":w,"height":h})
        for lang in "ar en fr es de tr ru zh ja ko pt it nl pl id uk vi el hi th fa ur".split():
            page.evaluate("l=>{setLanguage(l);HELP.set({on:true,delay:.4,stay:0})}",lang)
            page.wait_for_timeout(400)
            assert page.evaluate("document.documentElement.dir") == ("rtl" if lang in ("fa","ur","ar") else "ltr")
            errors = page.evaluate("""([l,ks])=>ks.filter(k=>{
                const mode=k.split("'")[1];
                const e=document.querySelector('.sp-pill[data-sp-mode="'+mode+'"]');
                if(!e) return true;
                const v=ERT_HELP.keys[k], actual=HELP.textOf({e})?.[1];
                if(!actual || /matrix|wenner|مصفوفة/i.test(actual) || !actual.includes(String(SP_PRESETS[mode].depth))) return true;
                if(l==='ar'||l==='en') return actual!==v[l==='ar'?0:1];
                return !actual || !actual.includes(String(SP_PRESETS[mode].depth)) || actual!==(ERT_HELP.extra[l]?.[k] || ERT_HELP[l]?.[k]) || v.includes(actual);
            })""",[lang,keys])
            assert not errors, (w,lang,errors)
            page.evaluate("""() => {
                const field = document.querySelector('.sp-pill[data-sp-mode=water]').cloneNode(true);
                field.className='';
                field.id='workHelpMirror';
                field.style.cssText='position:fixed;left:50px;top:150px;width:100px;z-index:99999';
                document.body.appendChild(field);
                field.dispatchEvent(new PointerEvent('pointerover',{bubbles:true,pointerType:'mouse',clientX:60,clientY:155}));
            }""")
            bubble = page.locator("#helpBubble.show")
            bubble.wait_for(state="visible", timeout=5000)
            page.wait_for_timeout(300)
            assert bubble.locator("span").inner_text() == page.evaluate("HELP.textOf({e:document.querySelector('.sp-pill[data-sp-mode=water]')})[1]")
            assert bubble.evaluate("e=>{let r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight&&e.scrollWidth<=e.clientWidth+1}"), (w,lang)
            page.evaluate("document.getElementById('workHelpMirror').remove()")
            page.evaluate("HELP.set({on:false})")
    browser.close()
