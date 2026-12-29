from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.route("http**://**/*", lambda route: route.abort())
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    page.evaluate("enterApp('new_gps')")
    for lang in ['ar','en']:
        page.evaluate('l=>setLanguage(l)',lang)
        for unit,spacing in [('m',2),('cm',200)]:
            result=page.evaluate("""([unit,spacing])=>{
                S.unit=unit; S.spacingVal=spacing;
                const value="A <sample> & ' "+String.fromCharCode(34);
                const cm=Object.fromEntries(['clientName','clientPhone','siteName','engineer','extraInfo','notes'].map(k=>[k,value]));
                const doc=new DOMParser().parseFromString(buildAiReportHtml(cm,runAiInterpretation()),'text/html');
                const xml=new DOMParser().parseFromString(_buildSurveyKmlStr(value,runAiInterpretation()),'application/xml');
                return [!doc.querySelector('sample'),doc.body.textContent.includes(value),!xml.querySelector('parsererror'),xml.querySelector('name').textContent.includes(value),_buildSurveyCsvStr().includes('Depth_Z_m'),Number(_buildRes2dinvDat('test').split(String.fromCharCode(10))[1])];
            }""",[unit,spacing])
            assert result==[True]*5+[2],(lang,unit,result)
    browser.close()
