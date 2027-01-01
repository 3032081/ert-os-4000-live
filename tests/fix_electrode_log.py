"""Run production snippets with synthetic data in an isolated Chromium page."""
from pathlib import Path
from playwright.sync_api import sync_playwright

html = (Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")


def section(start, end):
    i = html.index(start)
    return html[i:html.index(end, i)]


script = """async () => {
""" + r"""const hid=false,S={electrodes:[false,true].map((checked,i)=>({id:i+1,lat:30,lon:31,rc:7.25,checked}))};
""" + section("const rows = S.electrodes.map((e, i) => `<tr>", "    b.innerHTML = `<div") + r"""
function csv(){
""" + section("const rows = S.electrodes.map(e => `${e.id},", "  const blob = new Blob(") + r"""
  return rows.split('\n').map(r=>r.split(',').pop());
}
const values=csv();
return [rows.includes('—'),rows.split('7.25 kΩ').length===2,values[0]==='',values[1]==='7.25'];""" + "\n}"

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(timezone_id="UTC")
    checks = page.evaluate(script)
    browser.close()
    print(checks)
    assert all(checks), checks
