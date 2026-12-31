import csv
from io import StringIO
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width, height, lang in [(1440, 960, 'ar'), (390, 844, 'en')]:
        p = browser.new_page(viewport=dict(width=width, height=height), offline=True)
        p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
        p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
        p.evaluate("lang => {enterApp('new_gps'); setLanguage(lang)}", lang)
        p.wait_for_function('_entered')
        p.set_default_timeout(8000)

        # Synthetic points only. Force two observer deliveries past the first 250.
        p.evaluate("""() => {
            S.unit='m'; selCount.value='64'; selArray.value='full_matrix'; rebuildSurvey(false); // the program reads these two boxes
            S.electrodes.forEach((e,i,all)=>Object.assign(e,{lat:10+i/(all.length-1),lon:20+2*i/(all.length-1)})); // the place comes from the two nearest electrodes
            S.readings=S.readings.slice(0,525);
            S.scanIdx=S.readings.length;
        }""")
        assert p.evaluate('S.scanIdx') == 525
        p.locator('#btnRhoTable').click()
        rows = p.locator('#modalBody tbody tr')
        assert rows.count() == 250
        assert p.locator('#modalBody th').count()==13
        for target in (500,525):
            rows.last.scroll_into_view_if_needed()
            p.wait_for_function("n=>document.querySelectorAll('#modalBody tbody tr').length===n",arg=target)
        assert rows.evaluate_all('rs=>rs.map(r=>+r.cells[1].textContent)') == p.evaluate('S.readings.map(d=>d.seq)')
        for idx in (0,249,250,499,524):
            cells = rows.nth(idx).locator('td').all_text_contents()
            d = p.evaluate('i=>S.readings[i]',idx)
            f = d['xN']
            assert f"X: {d['x']}" in cells[4] and f"({'ق' if lang=='ar' else 'E'}{int(f*63+.5)+1})" in cells[4], cells
            assert f"{10+f:.6f}, {20+2*f:.6f}" in cells[4], cells
            assert cells[5].replace(' م','m') == f"{d['z']:.2f}m" and float(cells[9]) == d['rho']
            assert cells[10] == p.evaluate('r=>L10N.txt(rhoZoneLabel(r))',d['rho'])
        with p.expect_download() as event:
            p.locator('#modalActionBtn').click()
        download = event.value
        assert download.suggested_filename.lower().endswith('.csv')
        records = list(csv.DictReader(StringIO(download.path().read_text(encoding='utf-8-sig'))))
        assert [[float(row[k]) for k in ('Seq','X','Z','Rho_a')] for row in records] == p.evaluate(
            'S.readings.filter(d=>d.active!==false).map(d=>[d.seq,d.x,d.z,d.rho])')
        print(width,lang,'525 rows, GPS, depths, interpretations and CSV')
        p.close()
    browser.close()
