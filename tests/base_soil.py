"""Base soil of the site (BASE): suggested from the electrode check, the shortest readings and the maps, agreed or chosen by hand, kept for the place; the ground pictures follow it and no reading changes. And no button is flat in the 3D look."""
import pathlib, sys
from playwright.sync_api import sync_playwright
URL = 'file://' + str(pathlib.Path(__file__).resolve().parent.parent / 'index.html'); bad = []
def ok(name, c, extra=''):
    print('ok  ' if c else 'FAIL', name, '' if c else str(extra)[:500])
    if not c: bad.append(name)
SETR = "v=>{S.readings.forEach((d,i)=>{d.rho=v*(1+.05*Math.sin(i*7))})}"
FLAT = r"""()=>[...document.querySelectorAll('.modal button,.modal .btn,.modal select,.modal summary,#gLayersSheet button,.g-pin-card button')].filter(e=>{const r=e.getBoundingClientRect();if(r.width<9||e.matches('.b3,.hdr-orb')||e.closest('.hub'))return false;const s=getComputedStyle(e).boxShadow;return s==='none'||!/inset|0px [2-9]px/.test(s)}).map(e=>(e.id||e.className||e.tagName)+':'+e.textContent.trim().slice(0,20))"""
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto(URL); W = "getComputedStyle(document.getElementById('splashActions')).display!='none'"
    p.wait_for_function(W, timeout=90000); p.evaluate("applySplashPreset('gold');enterApp('new_gps');HELP.set({on:false})"); p.wait_for_timeout(400)
    sumr = "S.readings.map(d=>[d.rho,d.v,d.k].join()).join('|')"; r0 = p.evaluate(sumr)
    p.evaluate("window._soilTest=1;TOPO._set({kind:'lime',lith:'limestone',top:null});runContactCheck()"); p.wait_for_function("S.openModalId==='soil'&&BASE.res()", timeout=40000)
    q = p.evaluate("(({top,share,stab,n,c,agree})=>({top,share,stab,n,c,agree}))(BASE.res())"); ok('opens after the electrode check with a suggestion', q['top'] == 'lime' and q['n'] > 5 and q['c']['n'] == 16 and q['agree'], q); ok('nothing is agreed by itself', p.evaluate("BASE.now()===null&&GROUND.soil().auto"))
    ok('the page says that it is a simulation and no proof', 'محاكاة' in p.inner_text('#soilPage') and 'ليست إثباتًا' in p.inner_text('#soilPage')); im0 = p.evaluate("S.scanIdx=S.readings.length,ANA.real().toDataURL('image/jpeg',.5)")
    p.click('text=مطابقة، أوافق >> nth=0'); ok('agreed: the ground follows', p.evaluate("[GROUND.soil().key,BASE.now().by,GROUND.soil().auto]") == ['lime', 'ai', False])
    p.evaluate("BASE.choose()"); p.click("#soHand .so-k:nth-child(3)"); ok('chosen by hand', p.evaluate("[GROUND.soil().key,BASE.now().by]") == ['clay', 'hand']); ok('the picture of the report follows it', p.evaluate("ANA.real().toDataURL('image/jpeg',.5)") != im0)
    ok('the report names it, and says that the readings do not fit clay', p.evaluate("BASE.line()").count('<div>') == 2 and 'طين' in p.evaluate("buildAiReportHtml(getClientMeta(),runAiInterpretation())").split('so-rep')[1][:400]); ok('no reading changed', p.evaluate(sumr) == r0)
    for v, k in ((6, 'clay'), (5000, 'hard')): p.evaluate(SETR, v); p.evaluate("TOPO._set({kind:null,top:null,lith:''})"); ok(f'{v} ohm m points to {k}', p.evaluate("BASE.think().top") == k, p.evaluate("BASE.res().L.slice(0,3)"))
    p.evaluate(SETR, 90); ok('a value that fits many kinds is not called sure', p.evaluate("BASE.think().sure") < 2, p.evaluate("BASE.res().L")); p.evaluate("BASE.look('farm')"); ok('what the user sees counts', p.evaluate("BASE.res().top") == 'silt', p.evaluate("BASE.res().L.slice(0,3)"))
    p.evaluate("rebuildSurvey(true);closeModal(true);saveLastSession()"); p.reload(); p.wait_for_function(W, timeout=90000); p.evaluate("enterApp('resume');HELP.set({on:false})"); p.wait_for_timeout(400); ok('comes back after closing', p.evaluate("BASE.key()") == 'clay')
    ok('another place is another ground', p.evaluate("(()=>{const a=S.startLat;S.startLat+=.01;const k=BASE.key();S.startLat=a;return k===null&&BASE.key()==='clay'})()")); ok('a broken saved value is refused', p.evaluate("(()=>{const k=S.base;BASE.restore({key:'<img>',at:[1,2]});const r=S.base===null;BASE.restore(k);return r&&BASE.key()==='clay'})()"))
    for l in ('en', 'de', 'ru', 'ja'):
        p.evaluate("l=>{setLanguage(l);openModal('soil')}", l); p.wait_for_timeout(300); t = p.inner_text('#soilPage'); ok(l + ': one language', not any('\u0600' <= c <= '\u06ff' for c in t), t[:200]); p.evaluate("closeModal(true)")
    p.evaluate("setLanguage('ar')"); flat = []
    for k in 'soil ai_voice save_pin saved_pins files mcu manual safe update g_account map_sources S:ai_voice_cfg S:google S:maps S:ctl S:lock'.split(): p.evaluate("k=>k.startsWith('S:')?openSettings(k.slice(2)):openModal(k)", k); p.wait_for_timeout(200); flat += [(k, x) for x in p.evaluate(FLAT)]; p.evaluate('closeModal(true)')
    p.evaluate("toggleGMapLayersSheet(true)"); p.wait_for_timeout(200); flat += p.evaluate(FLAT); ok('no flat button in the 3D look', not flat, flat[:8]); ok('no page errors', not err, err[:3]); b.close()
print('failed:', bad or 'none'); sys.exit(1 if bad else 0)
