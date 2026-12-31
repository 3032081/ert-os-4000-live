"""Run with python win11_osk_full.py and Playwright Chromium."""
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def exercise(page):
    page.set_default_timeout(3500)
    page.route("**/*", lambda route: route.continue_()
               if route.request.url.startswith("file:") else route.abort())
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    page.evaluate("""() => {
        const field = document.createElement('textarea');
        field.id = 'keyboard-test';
        field.style.cssText = 'position:fixed;top:0;left:0;z-index:2147483647';
        document.body.append(field);
        field.focus();
        OSK.setCfg({sound:false, lang:'ar'});
        OSK.open();
    }""")
    field = page.locator("#keyboard-test")
    panel = page.locator("#oskPanel")
    expect(panel).to_be_visible()

    def key(label):
        return panel.locator(".osk-k").get_by_text(
            label, exact=True).first

    def toolbar(label):
        panel.locator(".osk-head").get_by_text(label, exact=True).click()

    def geometry(width):
        rect = panel.bounding_box()
        assert abs(rect["width"] - width) < 1, rect
        assert abs(rect["x"] - (page.viewport_size["width"] - width) / 2) < 1, rect

    for width in (390, 1280):
        page.set_viewport_size({"width": width, "height": 850})
        geometry(width)

    toolbar("⚙️")
    for mode, width in (("compact", 780), ("split", 1280), ("numpad", 360), ("full", 1280)):
        panel.locator("#oskCfgMode").select_option(mode)
        geometry(width)
        expect(panel.locator(".osk-gap")).to_have_count(4 if mode == "split" else 0)
        if mode == "split":
            assert panel.locator(".osk-gap").first.bounding_box()["width"] > 0
        if mode == "numpad":
            key("7").click()
            expect(field).to_have_value("7")
            key("مسح").click()
            expect(field).to_have_value("")

    for theme, color in (("light", "rgba(243, 243, 243, 0.97)"), ("gold", "rgba(7, 15, 31, 0.98)"),
                         ("dark", "rgba(32, 32, 32, 0.97)")):
        panel.locator("#oskCfgTheme").select_option(theme)
        expect(panel).to_have_css("background-color", color)

    suggestions = panel.locator(".osk-sug-bar .osk-sug")
    panel.locator("#oskCfgSug").uncheck()
    expect(suggestions).to_have_count(0)
    panel.locator("#oskCfgSug").check()
    toolbar("⚙️")
    expect(suggestions).to_have_count(5)
    key("ع").click()
    key("م").click()
    expect(suggestions).to_have_text(["عمق", "عميل"])
    suggestions.first.click()
    expect(field).to_have_value("عمق ")

    toolbar("😊")
    panel.locator(".osk-subpanel").get_by_text("🚀", exact=True).click()
    expect(field).to_have_value("عمق 🚀")
    # Only the app's in-memory history, never the system clipboard.
    toolbar("📋")
    history = panel.locator(".osk-subpanel")
    history.get_by_text("+ حفظ النص الحالي").click()
    field.fill("")
    history.get_by_text("عمق 🚀", exact=True).click()
    expect(field).to_have_value("عمق 🚀")
    toolbar("📋")

    field.fill("")
    for label in ("&123", "@", "1/2", "√", "2/2", "€", "ABC", "ب", "&123", "1/2"):
        key(label).click()
    marks = "ًٌٍَُِّْ"
    for mark in marks:  # the same mark is also on the second layer of a letter key, which is hidden
        panel.locator(".osk-k:visible").get_by_text(mark, exact=True).locator("visible=true").first.click()
    key("ABC").click()
    expect(field).to_have_value("@√€ب" + marks)

    field.fill("0123456789" * 5)
    key("⌫").hover()
    page.mouse.down()
    try:
        page.wait_for_function("() => document.querySelector('#keyboard-test').value.length <= 47")
    finally:
        page.mouse.up()
    remaining = field.input_value()
    assert remaining and ("0123456789" * 5).startswith(remaining)
    page.wait_for_timeout(200)  # More than three repeat intervals.
    expect(field).to_have_value(remaining)


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            exercise(browser.new_page(offline=True, service_workers="block"))
            print("Windows 11 OSK checks passed")
        finally:
            browser.close()
