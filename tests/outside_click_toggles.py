"""Offline UI regression. Run with python tests/outside_click_toggles.py."""
import re
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def check(page):
    page.route(re.compile(r"^https?://"), lambda route: route.abort())
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    find = page.locator
    work = find(".sp-pill[data-help-key=workTypes]")
    expect(work).to_contain_text("كل أنواع الأعمال ▾")
    work.click()
    expect(find("#modalBody button[data-work]").first).to_be_visible()
    close = find("#modalBg [data-i18n=closeBtn]").first
    close.click()
    # Enter via the files view to avoid starting GPS or a survey.
    find("#splashScreen button[data-i18n=files]").click()
    close.click()
    expect(find("#modalBg")).to_be_hidden()

    power, exit_button = find("#btnWinPower"), find("#btnCloseApp")
    expect(power).to_be_visible()
    expect(exit_button).to_be_visible()
    expect(power).to_have_text("⏻")
    expect(exit_button).to_have_text("✕")
    expect(power).to_have_css("background-image", re.compile(r"rgb\(220, 38, 38\)"))
    bottom, top = power.bounding_box(), exit_button.bounding_box()
    assert bottom["y"] >= top["y"] + top["height"] and abs(bottom["x"] - top["x"]) < 2

    for button, panel, collapsed in [
        ("#drawerEdgeBtn", "#drawer", "closed"),
        ("#btnArrGuide", "#arrGuideBody", None),
        ("#btnTaskbarBelow", "#botTaskbarBody", None),
        ("#btnHudMin", "#floatBot", "min"),
        ("#btnWgToggle", "#workGuideCard", "min"),
    ]:
        target = find(panel)
        if collapsed:
            marker = re.compile(rf"\b{collapsed}\b")
            expect(target).to_have_class(marker)
        else:
            expect(target).to_be_hidden()
        find(button).click()
        expect(target).to_be_visible()
        if collapsed:
            expect(target).not_to_have_class(marker)
        find(".brand-txt b").first.click()  # a neutral place: the status stack opens the communications window
        if collapsed:
            expect(target).to_have_class(marker)
        else:
            expect(target).to_be_hidden()

    find("#btnTomoTop").click()
    mode = find("#tm-mode-tog")
    expect(mode).to_be_visible()
    initial = page.evaluate("S.tomoMode")
    words = {"3d": re.compile("3D|ثلاثي الأبعاد"), "2d": re.compile("2D|ثنائي الأبعاد"), "ct": re.compile("CT|مقطعية"), "ct3": re.compile("3D CT|مقطعية ثلاثية"), "mr": re.compile("MRI|رنين"), "mr3": re.compile("3D MRI|رنين ثلاثي"), "xr": re.compile("X-ray|أشعة"), "xr3": re.compile("3D X-ray|أشعة إكس ثلاثية")}
    expect(mode).to_contain_text(words[initial])
    order = ["2d", "3d", "ct", "ct3", "mr", "mr3", "xr", "xr3"]  # one button: section, block, then CT, MR and X-ray, flat and in space
    k = order.index(initial)
    for expected in [order[(k + i) % len(order)] for i in range(1, len(order) + 1)]:
        mode.click()
        assert page.evaluate("S.tomoMode") == expected
        expect(mode).to_contain_text(words[expected])
    cal = find("#tm-cal")
    expect(cal).to_have_text("خطين X/Z")
    enabled = cal.evaluate("button => button.classList.contains('on')")
    for state in (not enabled, enabled):
        cal.click()
        for selector in ("#tm-cal", "#ms-cal"):
            assert find(selector).evaluate("button => button.classList.contains('on')") == state, selector
        assert page.evaluate("S.calOn") == state


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        check(browser.new_page(offline=True, viewport={"width": 1600, "height": 1000}))
        browser.close()
