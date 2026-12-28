from pathlib import Path
from playwright.sync_api import sync_playwright

app = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()


def boot(page, lang):
    page.goto(app) if page.url == 'about:blank' else page.reload()
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    assert page.locator('#bootPct').text_content().strip() == '100%'
    page.evaluate("l=>{enterApp('new_gps'); HELP.set({on:false}); setLanguage(l)}", lang)


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for lang in ('ar', 'en'):
        for width, height in [(390,844), (1280,720)]:
            page = browser.new_page(viewport={'width':width, 'height':height}, has_touch=width==390)
            page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
            boot(page, lang)
            # Synthetic users in an isolated browser context. No login data.
            assert page.evaluate("""()=>{
                const before=S.currentUser;
                try {
                    S.currentUser={user:'fixture-a'};
                    const key=userKey('ert_os_saved_files_v1');
                    localStorage.setItem(key,JSON.stringify([{name:'A'}]));
                    S.currentUser={user:'fixture-b'};
                    const other=userKey('ert_os_saved_files_v1');
                    if(key===other || getSavedFiles().length) return false;
                    localStorage.setItem(other,JSON.stringify([{name:'B'}]));
                    if(getSavedFiles()[0].name!=='B') return false;
                    S.currentUser={user:'fixture-a'};
                    return getSavedFiles()[0].name==='A';
                } finally { S.currentUser=before; }
            }""")
            page.close()
    browser.close()
