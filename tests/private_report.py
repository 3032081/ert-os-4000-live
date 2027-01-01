"""«Print without the site coordinates»: the place of a made-up site is looked for in the report, every file of the bundle, the shared text and the files of results; with the choice off they are as before."""
import pathlib, re, sys
from playwright.sync_api import sync_playwright
URL = 'file://' + str(pathlib.Path(__file__).resolve().parent.parent / 'index.html'); bad = []
def ok(name, c, extra=''):
    print('ok  ' if c else 'FAIL', name, '' if c else str(extra)[:600])
    if not c: bad.append(name)
LAT, LON = 23.718264, 33.462951 # a place of no meaning
# 23.718 / 33.463 in any writing, the name of the place, the number of the plot, links to a map or to the simulation
SECRET = re.compile(r'23\.718(2|\b)|33\.46(29|3\b)|ZEBRAPLACE|PLOT7788|maps\.google|google\.com/maps|[?&]sim=|macrostrat|"startLat"|<coordinates>', re.I)
GRAB = """async () => { const out = {}, ai = runAiInterpretation(), cm = getClientMeta(); out.report = buildAiReportHtml(cm, ai); out.share = _buildReportShareSummary(cm, ai);
  const pkg = buildAllFormatsPackage(); pkg.files.forEach(f => out[f.name] = f.data); out.names = pkg.files.map(f => f.name).join(' ') + ' ' + pkg.zipName;
  const old = [window.dl, HTMLAnchorElement.prototype.click, URL.createObjectURL, window.open, window.print]; let last = null, wait = [];
  URL.createObjectURL = b => { last = b; return 'blob:x'; }; HTMLAnchorElement.prototype.click = function(){ const n = this.download; wait.push(last.text().then(t => out['direct ' + n.replace(/_\\d.*(?=\\.)/, '')] = n + t)); };
  window.open = u => { out['open ' + u.slice(0, 15)] = decodeURIComponent(u); }; window.print = () => { out.printed = document.title + document.getElementById('printReportHost').innerHTML; };
  exportCsv(); exportElectrodesCsv(); exportKml(); exportElectrodesKml(); exportClientHtmlReport(); TOPO.csv(); if(S.grid.on) gridExportCsv(); shareAiReportSocial('whatsapp'); shareAiReportSocial('telegram'); exportAiPdfReport();
  await new Promise(r => setTimeout(r, 400)); await Promise.all(wait); [, HTMLAnchorElement.prototype.click, URL.createObjectURL, window.open, window.print] = old; return out; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto(URL)
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000)
    p.evaluate("""([a, o]) => { applySplashPreset('gold'); enterApp('new_gps'); HELP.set({on:false}); S.gpsLat = a + .0001; S.gpsLon = o; S.startLat = a; S.startLon = o; buildBentLine(); S.scanIdx = S.readings.length;
      localStorage.setItem(userKey('ert_os_client_meta_v1'), JSON.stringify({ clientName:'Client A', siteName:'ZEBRAPLACE', engineer:'E', extraInfo:'PLOT7788', notes:'note 5' })); openModal('ai_report'); }""", [LAT, LON]); p.wait_for_timeout(500)
    # heights above the sea, as taken from the map
    p.evaluate("()=>{TOPO.set('on',1);TOPO.pick('src','hand');for(let i=0;i<S.count;i++)S.topo.z[i]=731.5+i*.4;S.topo.pin=[];TOPO.hand(0,731.5)}"); p.wait_for_timeout(1500)
    off = p.evaluate(GRAB); ok('off: the report and the files hold the place', all(SECRET.search(off[k]) for k in off if re.search('report|share|Surfer|KML|kml|06_|07_|08_|Stakes|Electrodes|open|printed', k)), [k for k in off if not SECRET.search(off[k])])
    ok('the switch stands in the report and is off', p.evaluate("document.querySelectorAll('#modalBody .priv-row').length===1&&!PRIV.on()"))
    p.click('#modalBody .priv-row input'); p.wait_for_timeout(300)
    ok('one press: on, and kept', p.evaluate("PRIV.on()&&localStorage.getItem('ert_os_private_report_v1')==='1'")); ok('the print button says it', 'بدون إحداثيات' in p.evaluate("document.querySelector('[data-priv-print]').textContent"))
    ok('the boxes of the client keep what was written', p.evaluate("repSiteName.value==='ZEBRAPLACE'&&getClientMeta().extraInfo==='PLOT7788'"))
    on = p.evaluate(GRAB)
    for k, v in on.items(): m = SECRET.search(v); ok('no place in ' + k, not m, m and v[max(0, m.start() - 80):m.end() + 40])
    ok('no KML and no project file', not re.search('kml|json', on['names']) and not any('kml' in k.lower() for k in on), on['names'])
    ok('no height above the sea', not any(re.search(r'\b73[1-8]\.\d', v) for v in on.values()), [k for k, v in on.items() if re.search(r'\b73[1-8]\.\d', v)])
    ok('heights of the slope are still there', 'Topography' in next(v for k, v in on.items() if k.startswith('02_')) and '0.400' in next(v for k, v in on.items() if k.startswith('02_')))
    n = lambda h: p.evaluate("h=>{const d=document.createElement('div');d.innerHTML=h;return [...d.querySelectorAll('.rep-page')].map(e=>!!e.querySelector('.rep-sim')&&e.querySelector('.rep-sim').textContent.includes('محاكاة'))}", h)
    ok('the notice is on every page', all(n(on['report'])) and len(n(on['report'])) == len(n(off['report']))); ok('the readings are the same', p.evaluate("([a,b])=>{const c=h=>h.trim().split('\\r\\n').slice(1).map(l=>l.split(',').slice(0,10).join());return c(a).join()===c(b).join()}", [next(v for k, v in off.items() if k.startswith('07_')), next(v for k, v in on.items() if k.startswith('07_'))]))
    for k in (q for q in on if q[:3] in ('04_', '07_')): L = on[k].strip().split('\r\n'); sep = ',' if k[:2] == '07' else ' '; ok('head and rows agree: ' + k, len({len(re.findall(r'"[^"]*"|[^%s]+' % sep, l)) for l in L}) == 1, L[:2])
    w = p.evaluate("()=>{const h=[...document.querySelectorAll('#aiReportPreviewWrap table')].filter(t=>{const r=[...t.rows].map(r=>[...r.cells].reduce((n,c)=>n+c.colSpan,0));return new Set(r).size>1});return h.map(t=>t.rows[0].textContent)}"); ok('no table has a column too many', not w, w)
    ok('the survey keeps its place', p.evaluate("([a,o])=>S.startLat===a&&S.startLon===o&&S.electrodes[0].lat.toFixed(4)===a.toFixed(4)", [LAT, LON]))
    for lang in ('en', 'de'):
        p.evaluate("l=>{setLanguage(l);openModal('ai_report')}", lang); p.wait_for_timeout(500); ar = p.evaluate("()=>[...document.querySelectorAll('#modalBody .priv-row, #aiReportPreviewWrap')].map(e=>(e.innerText.match(/[^\\n]*[\\u0600-\\u06ff]+[^\\n]*/)||[''])[0]).join('')"); ok('no Arabic in ' + lang, not ar, ar)
    p.evaluate("setLanguage('ar');openModal('files')"); ok('the switch is in the files too', p.evaluate("document.querySelectorAll('#modalBody .priv-row.on').length===1"))
    p.evaluate("closeModal(true);S.grid.n=3;S.grid.gap=5;S.grid.w=10;S.grid.on=true;S.grid.lines=[0,1,2].map(()=>S.readings.map(r=>({...r})));S.grid.pts=[];gridInvalidate();TOPO.set('on',0)"); sq = p.evaluate(GRAB)
    for k, v in sq.items(): m = SECRET.search(v); ok('square: no place in ' + k, not m, m and v[max(0, m.start() - 80):m.end() + 40])
    p.evaluate("PRIV.set(false)"); ok('off again: the place is back', SECRET.search(p.evaluate("buildAiReportHtml(getClientMeta(),runAiInterpretation())")) is not None); ok('no page errors', not err, err); b.close()
print('failed:', bad or 'none'); sys.exit(1 if bad else 0)
