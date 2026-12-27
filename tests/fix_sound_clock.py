"""Run production snippets with synthetic data in an isolated Chromium page."""
from pathlib import Path
from playwright.sync_api import sync_playwright

html = (Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")


def section(start, end):
    i = html.index(start)
    return html[i:html.index(end, i)]


script = """async () => {
""" + r"""const document={documentElement:{lang:'ar'}, getElementById:()=>null};
const WIN_TIMEZONES=[], tz='Africa/Cairo';
let cfg={tz,mode:'auto'}, _netOffsetMs=0, _netSynced=false;
const getClockCfg=()=>cfg, saveClockCfg=c=>cfg=c;
Date.now=()=>Date.parse('2026-12-27T21:30:00Z');
const fetch=async url=>({ok:url.includes('timeapi.io'),json:async()=>({dateTime:'2026-12-28T00:30:00.0000000'})});
""" + section("function getCurrentClockParts()", "function onClockModeChange(") + r"""
""" + section("function stampFileName(base)", "function saveCurrentSurvey(") + r"""
await syncInternetTime();
const auto = _netSynced && stampFileName('T')==='T_2026-12-28_00-30-00';
function manual(dStr,tStr){
  let manualOffsetMs=0;
  {
""" + section("const target = new Date(", "    saveClockCfg({ mode, tz, fmt, manualOffsetMs });") + r"""
  cfg={mode:'manual',tz,manualOffsetMs};
  return stampFileName('T');
}
const name=manual('2026-12-27','23:30');
return [auto,name==='T_2026-12-27_23-30-00'];""" + "\n}"

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(timezone_id="UTC")
    checks = page.evaluate(script)
    browser.close()
    print(checks)
    assert all(checks), checks
