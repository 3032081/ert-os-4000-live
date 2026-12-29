from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.route("http**://**/*", lambda route: route.abort())
    # Serve a valid local raster so offline MapLibre requests do not create console errors.
    import re, struct, zlib
    def chunk(kind,data):
        return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data))
    tile=(bytes.fromhex('89504e470d0a1a0a')+
          chunk(b'IHDR',struct.pack('>IIBBBBB',256,256,8,6,0,0,0))+
          chunk(b'IDAT',zlib.compress(bytes(256*1025)))+chunk(b'IEND',b''))
    page.route(re.compile(r'https://(?:mt[0-3]\.google\.com/vt/|services\.arcgisonline\.com/|tile\.openstreetmap\.org/)'),
               lambda route: route.fulfill(content_type='image/png',body=tile,headers={'Access-Control-Allow-Origin':'*'}))
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    page.evaluate("enterApp('new_gps')")
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('console',lambda m: errors.append(m.text) if m.type=='error' and 'Failed to load resource' not in m.text else None)
    for lang in ['ar','en']:
        page.evaluate('l=>setLanguage(l)',lang)
        keys=page.evaluate("WORK_GROUPS.flatMap(g=>g[1].split(' '))")
        assert len(set(keys))==22
        for key in keys:
            assert page.evaluate("""key=>{
                const p=SP_PRESETS[key], expected=recommendWork(p).arr;
                chooseWork(key); updateWorkGuideCard();
                const body=document.getElementById('wgBody').textContent;
                return S.preset===key && S.arr===expected && body.includes(workText(p.i)) &&
                    S.surveyMethod===(WORK_METHOD_MAP[key]||'line') && body.includes(ERT_LIBRARY.sci[expected]||expected);
            }""",key),(lang,key)
        for method in 'line grid ves profile roll timelapse earthing ip sp crosshole'.split():
            assert page.evaluate("""key=>{
                const m=SURVEY_METHODS[key],label=m.label?m.label():surveyText(m.i);
                onSurveyMethodSelect({value:key});
                const ok=S.surveyMethod===key && document.getElementById('wgBody').textContent.includes(label);
                closeModal(true);return ok;
            }""",method),(lang,method)
        page.wait_for_timeout(300)
        errors = [e for e in errors if 'Failed to fetch' not in str(e)]
    assert not errors,errors
    browser.close()
