from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1366, "height": 768})
    page.route("http**://**/*", lambda route: route.abort())
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    page.evaluate("enterApp('new_gps')")
    page.locator("#selLangWrap .lang-btn").click()
    menu = page.locator("#selLangWrap_menu")
    menu.wait_for(state="visible")
    assert page.evaluate("m => m.parentElement === document.body", menu.element_handle())
    items = menu.locator("[data-lang], option, button").all()
    assert len(items) >= 22, len(items)
    labels = [item.inner_text().strip() for item in items if item.inner_text().strip()]
    assert len(labels) >= 22, len(labels)
    assert not labels[0].startswith(("العربية", "Arabic"))
    search = menu.locator("input").first
    search.fill("Greek")
    visible = menu.locator("[data-lang]:visible, option:visible, button:visible").all()
    assert visible, "search returned no language"
    page.evaluate("setLanguage('ar')")
    assert page.locator("html").get_attribute("dir") == "rtl"
    page.evaluate("setLanguage('en')")
    assert page.locator("html").get_attribute("dir") == "ltr"
    page.evaluate("setLanguage('ar')")
    assert page.locator("html").get_attribute("dir") == "rtl"
    print("language picker portal, search, ordering, and ar/en direction verified")
    browser.close()
