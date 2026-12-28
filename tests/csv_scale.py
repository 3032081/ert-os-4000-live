"""The viewer must use the imported range rather than the survey palette."""
from pathlib import Path
from playwright.sync_api import sync_playwright

html = (Path(__file__).resolve().parents[1] / 'index.html').read_text(encoding='utf-8')
start = html.index('function csvScale(')
palette = html.index('const COLOR_PALS = {')
end = html.index('\n}', html.index('function ertColorT(', palette)) + 2
source = 'const S = {};\n' + html[palette:end] + '\n' + html[start:html.index('function csvDraw(', start)]
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.add_script_tag(content=source)
    for key in (None, "res2d", "surfer", "zond"):
        if key:
            page.evaluate("k => { S.colorPal = k; }", key)
        assert page.evaluate("""() => {
      const scale = csvScale([1,10,100].map(rho=>({rho})));
      const narrow = csvScale([{rho:2200},{rho:2201}]);
      const same = csvScale([{rho:3},{rho:3}]);
      return !csvScale([]) && !same.html.includes('NaN') &&
        scale.color(10) === same.color(3) && scale.html.includes('Ω·m') &&
        narrow.color(2200)!==narrow.color(2201) && narrow.color(2201)===scale.color(100);
    }""")
    browser.close()
