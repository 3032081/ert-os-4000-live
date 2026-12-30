from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width, height, lang in [(1440, 960, "en"), (390, 844, "ar")]:
        page = browser.new_page(viewport={"width": width, "height": height}, has_touch=width < 500)
        page.route("http**://**/*", lambda route: route.abort())
        page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
        page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
        page.evaluate("(lang) => { enterApp('new_gps'); setLanguage(lang); }", lang)
        page.evaluate("S.mapDisabled=true; applyMapEnabledState()")
        page.locator("#fvRowSplit").wait_for(state="visible")
        page.locator("#fvColSplit").wait_for(state="visible")
        page.locator("#btnFvFullToggle").wait_for(state="visible")
        label = page.locator("#fvWinLbl")
        assert label.inner_text().strip() == "32", label.inner_text()
        page.locator("#fvReadScroll").wait_for(state="visible")
        page.locator("#fvRhoScroll").wait_for(state="visible")
        assert page.locator(".fv-sz-btn").count() == 0
        page.locator("#fvColSplit").click()
        page.locator("#fvRowSplit").click()
        assert page.locator("#fvWinLbl").inner_text().strip() == "32"
        print(width, lang, "current curve selectors verified")
        page.close()
    browser.close()
