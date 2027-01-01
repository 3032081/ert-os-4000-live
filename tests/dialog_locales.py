from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.route("http**://**/*", lambda route: route.abort())
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    page.evaluate("enterApp('new_gps')")
    for w,h in [(390,844),(1280,800)]:
        page.set_viewport_size({"width":w,"height":h})
        for lang in "hi th fa ur ar en".split():
            page.evaluate("l=>setLanguage(l)",lang)
            for call,sel in [("openModal('map_sources')","button[onclick*=egipto]"),("openSettings('backup_reset')","#inpBackupLabel"),("openModal('about')","#fbMessage")]:
                page.evaluate(call)
                page.wait_for_timeout(550)
                field = page.locator("#modalBody "+sel).first
                field.scroll_into_view_if_needed(timeout=6000)
                assert field.is_visible(), (lang,sel)
                assert field.evaluate("""(e,l)=>{
                    const text=e.placeholder||e.innerText, r=e.getBoundingClientRect();
                    const expected=l==='hi'?/[ऀ-ॿ]/:l==='th'?/[ก-๛]/:l==='en'?/[a-z]/i:/[ء-ی]/;
                    const help=HELP.textOf({e})?.[1]||'';
                    const peers=[...e.parentElement.children].filter(p=>p!==e&&p.matches('input,button,textarea,select'));
                    return expected.test(text)&&expected.test(help)&&r.left>=-1&&r.right<=innerWidth+1&&
                        e.scrollWidth<=e.clientWidth+1&&peers.every(p=>{let b=p.getBoundingClientRect();return !b.width||b.right<=r.left+1||b.left>=r.right-1||b.bottom<=r.top+1||b.top>=r.bottom-1});
                }""",lang), (w,lang,sel)
                if "egipto" in sel:
                    assert "Wayback" in page.locator("#modalBody").inner_text()
                    assert page.evaluate("(modalTitle.dataset.bi+' '+modalTitle.innerText).includes(L10N.txt('🗺️ مصدر الخريطة والصور التاريخية'))")
                page.evaluate("closeModal(true)")
    browser.close()
