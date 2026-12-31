from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width in [1280, 390]:
        page = browser.new_page(viewport={"width": width, "height": 720})
        page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
        page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
        page.evaluate("enterApp('new_gps')")
        for lang in ['ar','en']:
            page.evaluate("l=>setLanguage(l)", lang)
            page.evaluate("openSettings('keyboard_settings')")
            assert page.locator("#modalBody select[onchange*='mode:']").count() or page.locator("#modalBody").inner_text().count("لوحة مفاتيح" if lang=="ar" else "keyboard")
            page.evaluate("INPUT_UI.setCfg({oskLang:'en',oskScale:110})")
            assert page.evaluate("INPUT_UI.getCfg().oskScale")==110
            page.evaluate("openSettings('mouse_settings')")
            assert ("مؤشر الماوس" if lang=="ar" else "Pointer") in page.locator("#modalBody").inner_text()
            page.evaluate("INPUT_UI.setCfg({cursor:'cross'})")
            assert page.evaluate("INPUT_UI.getCfg().cursor")== 'cross'
            page.wait_for_function("t=>modalTitle.innerText.includes(t)", arg="إعدادات الماوس" if lang=="ar" else "Mouse", timeout=3000)
        page.close()
    browser.close()
