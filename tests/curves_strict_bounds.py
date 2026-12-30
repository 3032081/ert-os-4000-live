"""Chromium regression: field-view curves stay inside their measured panels at desktop/mobile ratios.
Run with: python3 tests/curves_strict_bounds.py
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = (Path(__file__).resolve().parents[1] / "index.html").as_uri()
CASES = [(1024, 768, "en"), (1024, 768, "ar"), (390, 844, "en"), (390, 844, "ar")]
RATIOS = (0.50, 0.30, 0.70)
IDS = ("fvInj", "fvRead", "fvRhoCurve")

def inside(inner, outer, eps=2):
    return (inner["x"] >= outer["x"] - eps and inner["y"] >= outer["y"] - eps
            and inner["x"] + inner["width"] <= outer["x"] + outer["width"] + eps
            and inner["y"] + inner["height"] <= outer["y"] + outer["height"] + eps)

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width, height, lang in CASES:
        page = browser.new_page(viewport={"width": width, "height": height},
                                has_touch=width < 500)
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.route("**/*", lambda route: route.continue_()
                   if route.request.url.startswith(("file:", "data:", "blob:"))
                   else route.abort())
        page.goto(ROOT)
        page.wait_for_function(
            "getComputedStyle(document.getElementById('splashActions')).display!='none'",
            timeout=60000)
        page.evaluate("(l)=>{enterApp('new_gps'); setLanguage(l)}", lang)
        for ratio in RATIOS:
            page.evaluate("""(ratio)=>{
                S.scanIdx = 4;
                S.readings = Array.from({length: 4}, (_, i) => ({
                    x: i + 1, z: i + 1, rho: 100 + i, active: true
                }));
                S.mapDisabled = true;
                applyMapEnabledState();
                window._fvRatio = ratio;
                openModal('crv');
            }""", ratio)
            page.wait_for_timeout(250)
            for ident in IDS:
                loc = page.locator("#" + ident)
                assert loc.count() == 1, (ident, width, lang, ratio)
                box = loc.bounding_box()
                assert box and box["width"] > 0 and box["height"] > 0, (ident, box)
                assert box["x"] >= -1 and box["y"] >= -1, (ident, box)
                assert box["x"] + box["width"] <= width + 1, (ident, box)
                assert box["y"] + box["height"] <= height + 1, (ident, box)
                parent = loc.locator("xpath=..").bounding_box()
                assert parent and inside(box, parent), (ident, box, parent)
        assert not errors, (width, lang, errors)
        page.close()
    browser.close()
print("curves strict bounds: OK")
