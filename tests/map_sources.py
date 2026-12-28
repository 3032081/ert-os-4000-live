"""Browser test for Map Source switcher & historical imagery (Band 52)."""
import functools
import http.server
import os
import re
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True)
            pg = b.new_page(viewport={"width": 1366, "height": 768})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(f"http://127.0.0.1:{port}/index.html", wait_until="load")
            pg.evaluate("if(typeof enterWorkspace==='function')enterWorkspace(false); else { const s=document.getElementById('splashScreen'); if(s)s.style.display='none'; }")
            pg.wait_for_timeout(300)

            assert pg.locator("#gBtnMapSource").count() == 1, "Missing #gBtnMapSource"
            assert pg.locator("#mapSourceBadge").count() == 1, "Missing #mapSourceBadge"

            pg.evaluate("openModal('map_sources')")
            pg.wait_for_timeout(200)
            assert pg.evaluate("S.openModalId") == "map_sources"
            assert pg.evaluate("ALLOW_NON_COMMERCIAL_MAP_SOURCES") is True

            pg.evaluate("setHistoricalMapSource('wayback', 3, 70)")
            pg.wait_for_timeout(150)
            badge = pg.locator("#mapSourceBadge").inner_text()
            assert "Esri Wayback" in badge and "2019" in badge and "70%" in badge, badge

            pg.evaluate("setHistoricalMapSource('corona')")
            pg.wait_for_timeout(150)
            badge2 = pg.locator("#mapSourceBadge").inner_text()
            assert "CORONA Atlas" in badge2 and "1960" in badge2, badge2

            pg.evaluate("setHistoricalMapSource('google')")
            pg.wait_for_timeout(150)
            assert "Google Maps" in pg.locator("#mapSourceBadge").inner_text()

            pg.evaluate("setLanguage('en'); openModal('map_sources')")
            pg.wait_for_timeout(150)
            txt = pg.locator("#modalBody").inner_text()
            ar = re.findall(r"[\u0600-\u06FF]+", txt)
            assert not ar, f"Arabic found in EN map_sources modal: {ar}"

            assert not errs, f"Page errors: {errs}"
            print("ok   map_sources: button, badge, Wayback year/opacity, CORONA & EN OK")
            b.close()
    finally:
        srv.shutdown()


if __name__ == "__main__":
    main()
