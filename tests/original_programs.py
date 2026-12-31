# Makers' manuals in the library, and targets of the report beside the original programs. The results are made up here: no program was run
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
ARAB = lambda t: any('؀' <= c <= 'ۿ' for c in t)
SHOT = sys.argv[1] if len(sys.argv) > 1 else ''
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=900)); errs = []
    p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.evaluate("HELP.set({on:false}); S.scen = 'gold_void'; selArray.value = 'dipole'; rebuildSurvey(true); S.scanIdx = S.readings.length"); p.wait_for_timeout(400)
    # library
    p.evaluate("openSettings('W:manual'); ERT_LIBRARY.select('originals')"); p.wait_for_timeout(300)
    n = p.evaluate("ERT_BOOKS.ORIG.length"); ok('every manual has its card and its own link', p.locator('#libDocBody .lib-ref').count() == n and p.evaluate("new Set(ERT_BOOKS.ORIG.map(o => o.u)).size") == n)
    ok('our own guides exist', p.evaluate("ERT_BOOKS.ORIG.every(o => ERT_LIBRARY.docs.some(d => d.id === o.at))"))
    if SHOT: p.screenshot(path=SHOT + '_lib.png')
    f = p.locator("#libDocBody input[type=file]").first
    f.set_input_files(dict(name='x.pdf', mimeType='application/pdf', buffer=b'not a pdf')); p.wait_for_timeout(300); ok('a file that is not a PDF is refused', not p.evaluate("ERT_ORIG.has('res2dinv')"))
    p.locator("#libDocBody input[type=file]").first.set_input_files(dict(name='my book.pdf', mimeType='application/pdf', buffer=b'%PDF-1.4\n1 0 obj<</Type/Catalog>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF')); p.wait_for_function("ERT_ORIG.has('res2dinv')"); p.wait_for_timeout(300)
    ok('own copy is kept', 'my book.pdf' in p.inner_text('#libDocBody')); p.locator("#libDocBody button[onclick^='ERT_ORIG.read']").first.click(); p.wait_for_selector('#libDocBody iframe'); ok('and is read inside the program', p.get_attribute('#libDocBody iframe', 'src').startswith('blob:'))
    p.evaluate("ERT_LIBRARY.select('originals'); ERT_ORIG.drop('res2dinv')"); p.wait_for_function("!ERT_ORIG.has('res2dinv')"); ok('and can be deleted', p.evaluate("ERT_ORIG.read('res2dinv').then(() => !document.querySelector('#libDocBody iframe'))"))
    # report
    p.evaluate("closeModal(true); openModal('ai_report')"); p.wait_for_timeout(900)
    T = p.evaluate("runAiInterpretation().anomalies.map(a => [a.x, a.z, a.rho])"); pages = p.locator('#aiReportPreviewWrap .rep-page'); N = pages.count(); ok('there are targets', len(T) > 1, T)
    c = pages.nth(N - 3).inner_text(); r = pages.nth(N - 2).inner_text(); ok('page of the colours: every program', all(k in c for k in ('RES2DINV', 'RES3DINV', 'EarthImager', 'Zond2D', 'Surfer', 'Voxler', 'pyGIMLi', 'ResIPy', 'E4D')), c[:300])
    ok('it says that the programs were not run', 'لم تُشغَّل' in c); ok('no result is written when none was added', 'لم تُضف نتيجة' in r and 'يؤكد الهدف' not in r)
    ok('conductivity turns the colours round', p.evaluate("PROG_CMP.pos('visit', 4000) < .2 && PROG_CMP.pos('res2d', 4000) > .8"))
    good = p.evaluate("(() => { const L = (S.count - 1) * spM(), D = effDepth(), o = ['Iteration 1', 'X  Depth  Resistivity  Conductivity', '0 1 100 0.01', '1 1 100 0.01', '2 1 100 0.01', 'Iteration 5', 'X  Depth  Resistivity  Conductivity']; for(let i = 0; i <= 60; i++) for(let j = 1; j <= 20; j++){ const v = evalSubsurface(i / 60, j / 20); o.push([(i / 60 * L).toFixed(2), (-j / 20 * D).toFixed(2), v.toFixed(2), (1 / v).toFixed(5)].join('  ')); } return o.join('\\n'); })()")
    def add(k, text): p.select_option('#progSel', k); p.set_input_files('#progFile', dict(name=k + '.xyz', mimeType='text/plain', buffer=text.encode())); p.wait_for_timeout(700); return p.locator('#aiReportPreviewWrap .rep-page').nth(N - 2).inner_text()
    r = add('res2d', good); ok('a result that holds the bodies confirms the targets', r.count('يؤكد الهدف') == len(T) and 'تؤكده كل النتائج' in r, r[-900:])
    ok('only the last iteration counts', p.evaluate("PROG_CMP.get()[0].p.length") == 61 * 20)
    flat = '\n'.join(f'{x},{z},120' for x in range(0, 160, 4) for z in range(1, 30, 2)); r = add('agi', flat); ok('an even result does not', r.count('لا يظهر') == len(T) and 'تؤكده بعض النتائج' in r, r[-900:])
    r = add('zond', 'hello\n1 2\n'); ok('a file without a table is refused', p.evaluate("PROG_CMP.get().length") == 2)
    over = p.evaluate("[...document.querySelectorAll('#aiReportPreviewWrap .rep-page')].map((e, i) => [i + 1, e.scrollHeight - e.clientHeight, e.scrollWidth - e.clientWidth]).filter(x => x[1] > 2 || x[2] > 2)"); ok('nothing leaves the page', not over, over)
    if SHOT:
        p.evaluate("document.querySelectorAll('.modal,.modal *').forEach(e => { if(getComputedStyle(e).overflowY !== 'visible' && !e.closest('.rep-page')) e.style.overflow = 'visible'; }); document.querySelectorAll('.modal-h').forEach(e => e.style.position = 'static')"); p.set_viewport_size(dict(width=1366, height=1500)); p.wait_for_timeout(3500)
        for i, m in ((N - 3, 'col'), (N - 2, 'res')): p.locator('#aiReportPreviewWrap .rep-page').nth(i).screenshot(path=f'{SHOT}_{m}.png')
    for l in ('en', 'fr', 'es'):
        p.evaluate(f"setLanguage('{l}'); closeModal(true); openModal('ai_report')"); p.wait_for_timeout(1000); t = ' '.join(p.locator('#aiReportPreviewWrap .rep-page').nth(i).inner_text() for i in (N - 3, N - 2)); w = p.evaluate("document.getElementById('progSel').closest('.card').innerText"); ok(l + ': no Arabic', not ARAB(t + w), [x for x in (t + w).split('\n') if ARAB(x)][:5])
    p.evaluate("PROG_CMP.drop('res2d'); PROG_CMP.drop('agi')"); ok('removed', p.evaluate("PROG_CMP.get().length") == 0); ok('no page errors', not errs, errs[:3]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
