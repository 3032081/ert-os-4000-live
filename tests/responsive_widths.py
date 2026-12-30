"""Run python tests/responsive_widths.py with Playwright Chromium installed."""
import re
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


URL = (Path(__file__).resolve().parents[1] / "index.html").as_uri()
SIZES = ((1280, 720), (1024, 768), (390, 844))

# Mobile toolbar rows deliberately scroll within their own viewport.
MEASURE = """
async () => {
    await document.fonts.ready;
    await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
    const errors = [];
    const get = selector => document.querySelector(selector);
    const rect = selector => get(selector).getBoundingClientRect();
    for (const selector of ['html', 'body', '#topHdr', '#miniSec']) {
        const el = get(selector);
        if (el.scrollWidth > el.clientWidth + 1)
            errors.push(selector + ' horizontal overflow ' + (el.scrollWidth - el.clientWidth));
    }
    for (const selector of ['#topHdr', '.hdr-row1', '#btnCloseApp', '#btnWinPower',
                            '#miniSec', '.mini-sec-h']) {
        const r = rect(selector);
        if (!r.width || !r.height || r.left < -1 || r.right > innerWidth + 1 ||
            r.top < -1 || r.bottom > innerHeight + 1)
            errors.push(selector + ' outside viewport ' + JSON.stringify(r));
    }
    const close = rect('#btnCloseApp'), power = rect('#btnWinPower');
    if (close.bottom > power.top || Math.abs(close.left - power.left) > 1)
        errors.push('exit controls overlap or are misaligned');
    for (const selector of ['#btnCloseApp', '#btnWinPower']) {
        const r = rect(selector);
        const hit = document.elementFromPoint(r.x + r.width/2, r.y + r.height/2);
        if (!get(selector).contains(hit) || r.bottom > rect('#topHdr').bottom + 1 ||
            r.top < rect('#topHdr').top - 1)
            errors.push(selector + ' obscured or outside header');
    }
    if (rect('#topHdr').bottom > rect('#miniSec').top + 1 ||
        rect('.mini-sec-h').bottom > rect('#miniSec').bottom + 1)
        errors.push('header or section toolbar overlaps content');
    for (const group of ['.hdr-row1', '.hdr-right', '.hdr-acts', '.mini-sec-h > .row']) {
        const children = [...get(group).children].filter(el => el.offsetWidth && el.offsetHeight &&
            !['absolute', 'fixed'].includes(getComputedStyle(el).position));
        for (const [i, el] of children.entries()) {
            const a = el.getBoundingClientRect();
            for (const peer of children.slice(i + 1)) {
                const b = peer.getBoundingClientRect();
                if (Math.min(a.right,b.right) - Math.max(a.left,b.left) > 1 &&
                    Math.min(a.bottom,b.bottom) - Math.max(a.top,b.top) > 1)
                    errors.push(group + ' overlap ' + (el.id || el.className) +
                                ' / ' + (peer.id || peer.className));
            }
        }
    }
    return errors;
}
"""


def check(browser, width, height, language):
    page = browser.new_page(offline=True, viewport={"width": width, "height": height})
    try:
        page.route(re.compile(r"^https?://"), lambda route: route.abort())
        page.add_init_script(f"localStorage.setItem('ert_os_lang_v1', '{language}')")
        page.goto(URL)
        expect(page.locator("html")).to_have_attribute("lang", language)
        expect(page.locator("html")).to_have_attribute("dir", "rtl" if language == "ar" else "ltr")
        page.locator("#splashScreen button[data-i18n=files]").click()
        page.locator("#modalBg [data-i18n=closeBtn]").first.click()
        expect(page.locator("#modalBg")).to_be_hidden()
        expect(page.locator("#splashScreen")).to_be_hidden()
        expect(page.locator("#btnCloseApp")).to_have_text("✕")
        expect(page.locator("#btnWinPower")).to_have_text("⏻")
        expect(page.locator("#miniSec")).to_be_visible()
        return page.evaluate(MEASURE)
    finally:
        page.close()


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        failures = []
        for size in SIZES:
            for lang in ("ar", "en"):
                label = f"{size[0]}x{size[1]} {lang}"
                print(label, flush=True)
                failures.extend(f"{label} {issue}" for issue in check(browser, *size, lang))
        browser.close()
        assert not failures, "\n".join(failures)
