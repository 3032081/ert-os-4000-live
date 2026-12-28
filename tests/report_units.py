from pathlib import Path
from playwright.sync_api import sync_playwright
html = (Path(__file__).resolve().parents[1]/'index.html').read_text(encoding='utf8')
rows = [line.strip() for line in html.splitlines() if 'قطب × ${fmtD(spM())}' in line or '− 1) × ${fmtD(spM())}' in line]
assert len(rows)==2
helpers = '\n'.join(line for line in html.splitlines() if line.startswith(('function spM()', 'function fmtD(')))
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    for unit,spacing,total in [('m',2,'30.00m'),('cm',.25,'3.75cm')]:
        for row in rows:
            result = page.evaluate("S=>{"+helpers+"\nconst Lm=(S.count-1)*spM();return `"+row+"`}",dict(unit=unit,count=16,spacingVal=spacing))
            assert '(16 − 1)' in result and total in result, result
    browser.close()
