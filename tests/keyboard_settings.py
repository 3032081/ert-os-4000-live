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
            assert page.locator("text=لوحة المفاتيح الافتراضية داخل التطبيق").count() or page.locator("text=Virtual keyboard").count()
            page.evaluate("INPUT_UI.setCfg({oskLang:'en',oskScale:110})")
            assert page.evaluate("INPUT_UI.getCfg().oskScale")==110
            page.evaluate("openSettings('mouse_settings')")
            assert page.locator("text=تحكم الماوس داخل التطبيق").count() or page.locator("text=Mouse").count()
            page.evaluate("INPUT_UI.setCfg({cursor:'cross'})")
            assert page.evaluate("INPUT_UI.getCfg().cursor")== 'cross'
            page.evaluate("openSettings('input_devices')")
            assert page.locator("text=إعدادات لوحة المفاتيح").count()
        page.close()
    browser.close()
