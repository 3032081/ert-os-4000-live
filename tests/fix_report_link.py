"""Run production snippets with synthetic data in an isolated Chromium page."""
from pathlib import Path
from playwright.sync_api import sync_playwright

html = (Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")


def section(start, end):
    i = html.index(start)
    return html[i:html.index(end, i)]


script = """async () => {
""" + r"""const S={grid:{on:false},startLat:30,startLon:31,count:8,readings:[]};
const REAL={cur:()=>false,use:()=>{}}, location={protocol:'https:',origin:'https://example.invalid',pathname:'/'};
const document={getElementById:()=>({classList:{add(){}}})};
const syncScanBtns=()=>{}, updateQualityBar=syncScanBtns, drawAllMapLayers=syncScanBtns,
      drawMiniSection=syncScanBtns, setTimeout=syncScanBtns;
function rebuildSurvey(){S.readings=[1,2,3].map(a=>({a,b:4,m:5,n:6,active:true}))}
""" + section("const quadKey =", "function tickReading(") + r"""
""" + section("function buildSimulationShareUrl(cm)", "function copySimShareUrl(") + r"""
""" + section("function applySimFromUrl()", "if(!applySimFromUrl())") + r"""
function roundTrip(){
  location.search=new URL(buildSimulationShareUrl({})).search;
  return applySimFromUrl() && S.readings.map(d=>+d.active).join('');
}
rebuildSurvey();
const all=roundTrip();
S.readings[1].active=false;
return [all==='111',roundTrip()==='101'];""" + "\n}"

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(timezone_id="UTC")
    checks = page.evaluate(script)
    browser.close()
    print(checks)
    assert all(checks), checks
