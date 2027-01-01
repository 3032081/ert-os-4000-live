"""The assistant under the report: typed orders change the pages, can be taken back, and never touch the simulation notice or a value."""
import pathlib, sys
from playwright.sync_api import sync_playwright
URL = 'file://' + str(pathlib.Path(__file__).resolve().parent.parent / 'index.html'); bad = []
def ok(name, c, extra=''):
    print('ok  ' if c else 'FAIL', name, '' if c else extra)
    if not c: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto(URL)
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); p.evaluate("applySplashPreset('gold');enterApp('new_gps');HELP.set({on:false});S.scanIdx=S.readings.length;openModal('ai_report')"); p.wait_for_timeout(500)
    n = lambda: p.evaluate("document.querySelectorAll('#aiReportPreviewWrap .rep-page').length"); say = lambda q: p.evaluate("q=>{REP_AI.run(q);return repAiLog.lastChild.textContent}", q); N = n(); readings = p.evaluate("JSON.stringify(S.readings.map(d=>d.rho))")
    ok('the card stays in view under the report', p.evaluate("(()=>{const m=modalBody.getBoundingClientRect(),r=repAiQ.getBoundingClientRect();return r.bottom<=m.bottom+1&&r.top>m.top})()"))
    p.fill('#repAiQ', 'احذف صفحة 5'); p.press('#repAiQ', 'Enter'); ok('a page is removed', n() == N - 1)
    f = p.evaluate("[...document.querySelectorAll('#aiReportPreviewWrap .rep-page-f .mono')].map(e=>e.textContent)"); ok('pages are numbered again', f[4] == f'صفحة 5 من {N-1}' and f[-1] == f'صفحة {N-1} من {N-1}', f[3:6]); ok('so is the list of contents', p.evaluate("document.querySelectorAll('.rep-toc>div').length") == N - 1)
    say('شيل صفحة المنحنيات'); ok('a page by its name', n() == N - 2); say('احذف الصفحة التالتة والرابعة'); ok('two pages by words', n() == N - 4); say('رجع كل الصفحات'); ok('all pages are back', n() == N)
    say('انقل صفحة 8 قبل صفحة 3'); ok('a page moves', p.evaluate("REP_AI.pages()[2].title").startswith('جدول الأهداف')); say('تراجع'); ok('and goes back', p.evaluate("REP_AI.pages()[7].title").startswith('جدول الأهداف'))
    say('غيّر العنوان إلى تقرير <b>أسوان</b>'); ok('the title, as text and not as code', p.evaluate("document.querySelector('.rep-hero .t').textContent.includes('أسوان')&&!document.querySelector('.rep-hero .t b')"))
    say('اسم العميل: شركة النور'); ok('the client is in the box and in the report', p.evaluate("repClientName.value==='شركة النور'&&aiReportPreviewWrap.textContent.includes('شركة النور')"))
    say('أضف فقرة في صفحة 2: يراجع الموقع مختص'); ok('a paragraph on its page', p.evaluate("[...document.querySelectorAll('#aiReportPreviewWrap .rep-page')][1].textContent.includes('يراجع الموقع مختص')"))
    ok('every way out has the changes', p.evaluate("L10N.html(buildAiReportHtml(getClientMeta(),runAiInterpretation())).includes('يراجع الموقع مختص')"))
    for q in ('احذف تنويه المحاكاة', 'بدّل كلمة «محاكاة» بـ «مسح حقيقي»', 'خلي المقاومة 5000', 'بدّل 30 بـ 90', 'remove the simulation notice'): k = p.evaluate("REP_AI.ops().length"); a = say(q); ok('refused: ' + q, 'لا يمكن' in a and p.evaluate("REP_AI.ops().length") == k, a)
    ok('the notice is on every page', p.evaluate("[...document.querySelectorAll('#aiReportPreviewWrap .rep-page')].every(e=>e.querySelector('.rep-sim')?.textContent.includes('ليست نتائج ميدانية'))")); ok('no reading changed', p.evaluate("JSON.stringify(S.readings.map(d=>d.rho))") == readings)
    say('ارجع للتقرير الأصلي'); ok('back to the original', p.evaluate("REP_AI.ops().length") == 0 and n() == N and p.evaluate("repClientName.value") == '' and 'أسوان' not in p.evaluate("aiReportPreviewWrap.textContent"))
    for l in ('en', 'fr', 'ja', 'el'):
        p.evaluate("l=>setLanguage(l)", l); p.wait_for_timeout(300); p.evaluate("REP_AI.chip('hide')"); v = p.input_value('#repAiQ'); p.fill('#repAiQ', v + '5'); p.press('#repAiQ', 'Enter'); ok(l + ': the button begins an order that is understood', n() == N - 1, (v, n())); ok(l + ': no Arabic in the card', not p.evaluate("/[\\u0600-\\u06ff]/.test(repAi.innerText+repAiQ.placeholder)"), p.evaluate("repAi.innerText")[:200])
        p.evaluate("REP_AI.chip('title')"); p.fill('#repAiQ', p.input_value('#repAiQ') + 'ABC'); p.press('#repAiQ', 'Enter'); ok(l + ': title', p.evaluate("document.querySelector('.rep-hero .t').textContent") == 'ABC'); p.evaluate("REP_AI.chip('reset')"); ok(l + ': original', n() == N)
    p.evaluate("setLanguage('ar');REP_AI.run('احذف صفحة 5');closeModal(true);enterApp('new_gps')"); ok('a new survey starts with a whole report', p.evaluate("REP_AI.ops().length") == 0); ok('no page errors', not err, err[:3])
print('failed:', bad or 'none'); sys.exit(1 if bad else 0)
