"""Offline Chromium regression tests. All native calls are simulated."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
WIDTHS = (1280, 1024, 390)


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        context = browser.new_context(offline=True, reduced_motion="reduce")
        page = context.new_page()
        page.set_default_timeout(2500)
        page.on("pageerror", lambda exc: print("Browser error:", exc))
        page.add_init_script(MOCK)
        page.goto((ROOT / "index.html").as_uri())
        run(page)
        browser.close()

# The application implements Windows-style OSK in HTML. No native keyboard is launched.
MOCK = """window.open = () => null;
Object.defineProperty(navigator,'virtualKeyboard',{value:{show(){},hide(){}}});"""
LAYOUT = """() => {
 const issues=[], h=document.querySelector('#topHdr').getBoundingClientRect();
 for(const group of document.querySelectorAll('#topHdr,.hdr-row1,.hdr-right,.hdr-acts,#hdrSearchBox,#hdrStatusStack,.brand,.hdr-extra')){
  const box=group.getBoundingClientRect(), name=e=>e.id||e.className||e.tagName;
  const rects=[...group.children].map(e=>[name(e),e.getBoundingClientRect()]).filter(([,r])=>r.width&&r.height);
  for(const [i,[n,r]] of rects.entries()){
   if(r.top<h.top-1||r.bottom>h.bottom+1||((r.left< -1||r.right>innerWidth+1)&&!group.closest('.hdr-acts,.hdr-extra') )) issues.push(n+' outside');
   for(const [m,s] of rects.slice(i+1))
    if(Math.min(r.right,s.right)-Math.max(r.left,s.left)>1&&Math.min(r.bottom,s.bottom)-Math.max(r.top,s.top)>1) issues.push(n+' overlaps '+m);
  }
 }
 return issues;
}"""
HIT = """e=>{const b=e.getBoundingClientRect();return document.elementFromPoint(b.x+b.width/2,b.y+b.height/2)===e}"""


def run(page):
    failures = []
    def check(ok, label):
        if not ok:
            failures.append(label)
    page.evaluate("document.getElementById('splashScreen').classList.add('hidden')")
    page.wait_for_function('!!window.INPUT_UI && !!window.AI_SEARCH')
    page.wait_for_timeout(350)
    page.evaluate("closeModal(true)")
    search = page.locator('#hdrSearchInp')
    settings = page.evaluate('SET_NAV.map(x=>x[0])')
    import re
    src = (ROOT / 'index.html').read_text()
    modals = sorted(set(re.findall(r"if\s*\(id\s*===\s*'([\w]+)'", src[src.index('function openModal('):src.index('function closeModal(')])) - {'settings'})
    for width in WIDTHS:
        page.set_viewport_size(dict(width=width, height=844))
        page.wait_for_timeout(150)
        wide = search.is_visible() # in the compact header the box gives way to the search button
        if wide: search.scroll_into_view_if_needed()
        for expanded in [True,False]:
            page.evaluate("v=>topHdr.classList.toggle('expanded',v)", expanded)
            check(not (issues:=page.evaluate(LAYOUT)), (width, expanded,issues))
            print(width, "expanded", expanded, "layout findings", issues, flush=True)
        try:
            if not wide:
                page.locator('#btnGlobalSearch').click()
                search = page.locator('#aiSearchInput')
            search.click()
            search.fill('osk')
            page.locator('#aiSearchModal.show .ais-item').first.wait_for()
            check('لوحة' in page.locator('.ais-item').first.inner_text(), (width,'wrong result'))
            if wide: page.evaluate("AI_SEARCH.close()")
            search.fill('')
            search.focus()
            page.locator('#oskFab').click()
            panel = page.locator('#oskPanel.show')
            panel.wait_for()
            panel.get_by_text('1', exact=True).click()
            check(search.input_value()=='1', (width,'OSK input'))
            page.evaluate("OSK.close();AI_SEARCH.close()")
            if wide: search.fill('')
        except Exception as exc:
            failures.append((width,'workspace search/keyboard',str(exc)[:250]))
        finally:
            page.evaluate('OSK.close();AI_SEARCH.close()')
            search = page.locator('#hdrSearchInp')
        blocked=[]
        for key in settings + modals:
            try:
                page.evaluate("k=>"+("openSettings(k)" if key in settings else "openModal(k)"),key)
                check(page.locator('#modalBg.open').is_visible(), (width,key,'page unavailable'))
                check(not (layout:=page.evaluate(LAYOUT)), (width,key,layout))
                # every window has its own search and assistant buttons
                btn = page.locator('#modalSearchBtn')
                if not (btn.is_visible() and page.locator('#modalAiBtn').is_visible()):
                    blocked.append(key)
                else:
                    btn.click()
                    page.locator('#aiSearchInput').fill('osk')
                    check(page.locator('#aiSearchModal.show .ais-item').count()>=2,(width,key,'search'))
                    before = page.evaluate('[S.openModalId,S.settingsPage]')
                    page.keyboard.press('Escape')
                    check(not page.locator('#aiSearchModal.show').count() and page.evaluate('[S.openModalId,S.settingsPage]')==before,(width,key,'Escape closes only the search'))
            except Exception as exc:
                failures.append((width,key,str(exc)[:110]))
            finally:
                page.evaluate('closeModal(true)')
        print(width,'blocked search',len(blocked),'of',len(settings+modals), blocked,flush=True)
        check(not blocked,(width,'blocked',len(blocked)))
    page.evaluate("openSettings('mouse_settings')")
    page.locator('button[onclick*="cursor:\'cross\'"]').click()
    check(page.evaluate("(document.getElementById('ertCursorStyle')?.textContent||'').includes('cursor')"), 'cursor')
    page.evaluate("openSettings('keyboard_settings')")
    page.locator('select[onchange*="oskLang"]').select_option('en')
    page.locator('input[oninput*="oskScale"]').evaluate("e=>{e.value=110;e.dispatchEvent(new Event('input'))}")
    check(page.evaluate("Math.abs(parseFloat(getComputedStyle(oskPanel).zoom)-1.1)<0.001"),'scale')
    page.locator('input[onchange*="oskEnabled"]').uncheck()
    page.evaluate('closeModal(true)')
    if search.is_visible(): search.focus()
    else: page.evaluate("AI_SEARCH.search('')")
    check(not page.locator('#oskFab').is_visible(),'disabled OSK still visible')
    check(page.evaluate("""()=>{const c=JSON.parse(localStorage.ert_os_input_cfg_v1);
        return c.cursor==='cross'&&c.oskLang==='en'&&c.oskScale===110&&!c.oskEnabled}"""),'storage')
    print('Failures:', failures)
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
