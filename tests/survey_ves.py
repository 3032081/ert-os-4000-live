"""Numerical and browser checks of simulated VES."""
import base64
import os
import sys
os.set_blocking(sys.stdout.fileno(),True)
from pathlib import Path
from playwright.sync_api import sync_playwright

app = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width':1366, 'height':768})
    page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
    page.goto(app)
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    assert page.locator('#bootPct').text_content().strip() == '100%'
    page.evaluate("enterApp('new_gps'); HELP.set({on:false})")
    assert page.evaluate("""()=>{const prev=document.documentElement.lang;
      try {return Object.keys(LANG_CC).every(lang=>{
        document.documentElement.lang=lang;
        if(WORK_LABELS[lang]?.length!==34 || SURVEY_LABELS[lang]?.length!==18)return false;
        if(!WORK_LABELS[lang].every((v,i)=>v.trim() && workText(i)===v))return false;
        if(!SURVEY_LABELS[lang].every((v,i)=>v.trim() && surveyText(i)===v))return false;
        const box=workMethodBox('test-unmatched-array');
        if(!WORK_GUIDE_MESSAGES[lang].every(v=>box.includes(v)))return false;
        return ['layer','vein','block'].every(k=>surveyHint(k).includes('2D') && (['ar','en'].includes(lang)||surveyHint(k).includes(SURVEY_HINTS[lang][{layer:0,vein:2,block:4}[k]])))
      })} finally {document.documentElement.lang=prev}}""")
    for lang in ('ar','en'):
        page.set_viewport_size({'width':390 if lang=='ar' else 1366,'height':844})
        page.evaluate("l=>{setLanguage(l);openSettings('arrays')}",lang)
        page.locator("button[onclick=\"openSettings('surveyLesson')\"]:visible").first.click()
        assert page.locator('[data-lesson] svg').count()==10
        assert ('دون حقن' if lang=='ar' else 'without injection') in page.locator('[data-lesson=sp]').inner_text()
        page.evaluate("openSettings('arrays')")
        assert page.evaluate("""()=>Object.values(SP_PRESETS).every(p=>{
            const k=recommendWork(p).arr; ARR_GUIDE.openPage(k); // every array has its own page
            if(document.querySelectorAll('.ag-grid [data-work-guide]').length!==1)return false;
            const box=document.querySelector('.ag-grid [data-work-guide="'+k+'"]');
            return box && box.textContent.includes(workText(p.i)) && box.textContent.includes(surveyText(S.grid.on?2:1));
        })""")
        page.evaluate('closeModal(true)')
        page.evaluate("l=>{setLanguage(l);document.querySelector('[data-help-key=workTypes]').click()}",lang)
        assert page.locator('[data-work]').count()==22
        assert page.locator('#btnSurveyMethods').count()==1
        assert page.locator('[data-work] [data-geometry]').count()==22
        for key, phrase in [('water','طبقات' if lang=='ar' else 'layers'),('gold','امتداد' if lang=='ar' else 'strike'),('void','جسم' if lang=='ar' else 'body')]:
            assert phrase in page.locator(f'[data-work="{key}"] [data-geometry]').inner_text()
        assert page.locator('[data-work=earthing] [data-geometry=earthing]').count()==1
        page.locator('.work-menu #btnSurveyMethods').click()
        assert page.locator('[data-method]').evaluate_all("els=>els.map(e=>e.dataset.method)") == ['line','grid','ves','profile','roll','timelapse','earthing','ip','sp','crosshole']
        page.locator('#backToWorks').click()
        assert page.locator('[data-work]').count()==22
        page.locator('.work-menu #btnSurveyMethods').click()
        assert page.locator('[data-method]').count() >= 3
        page.locator('[data-method=ves]').press('Enter')
        page.locator('#vesModel').select_option('1')
        page.evaluate("runVes(true)")
        page.wait_for_selector('#vesResult tbody tr', timeout=60000)
        assert page.locator('#vesResult svg').count() == 1
        if lang == 'ar':
            data=base64.b64encode(page.locator('.ves-view').screenshot(type='jpeg',quality=62)).decode('ascii')
            for i in range(0,len(data),3000): print('MENU54 ar',i,data[i:i+3000],flush=True)
        page.evaluate("closeModal(true)")
    data = page.evaluate("""() => {
        const a=vesForward(false), b=vesForward(true);
        const o=INV.run({N:b.N,quads:b.quads,rhoa:b.rhoa,per:.5,maxIter:6});
        return [a.rhoa, b.rhoa, b.quads, o.rms];
    }""")
    a,b,q,misfit = data
    assert max(abs(x-100) for x in a) < .001, a
    assert 90 < b[0] < 100 and 20 < b[-1] < 35 and all(i>j for i,j in zip(b,b[1:])), b
    assert all(a+b==m+n==34 for a,b,m,n in q), q
    assert misfit < 5, misfit
    browser.close()
