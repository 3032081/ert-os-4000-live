"""Responsive single-row layout checks for the main FAB/action rows."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=(Path(__file__).resolve().parents[1]/"index.html").as_uri()

def run(page):
    for width,height in ((1024,768),(1366,768),(1920,1080)):
        page.set_viewport_size({"width":width,"height":height})
        page.goto(ROOT)
        page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
        page.evaluate("enterApp('new_gps')")
        page.wait_for_function("_entered")
        for selector in ("#mainActionRow","#splashActions","#runBar"):
            row=page.locator(selector)
            assert row.count() == 1, f"missing required row {selector} at {width}x{height}"
            assert row.is_visible(), f"hidden required row {selector} at {width}x{height}"
            box=row.bounding_box()
            assert box and box["height"] < 80, f"row wrapped or collapsed: {selector} {box}"
            white=row.evaluate("(e)=>getComputedStyle(e).whiteSpace")
            assert white == "nowrap", f"{selector} white-space={white}"
        page.wait_for_timeout(100)

if __name__=="__main__":
    with sync_playwright() as pw:
        b=pw.chromium.launch()
        try: run(b.new_page(offline=True))
        finally b.close()
