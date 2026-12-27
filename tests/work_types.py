"""Work types: local synthetic survey only. Run python tests/work_types.py."""
import base64
import os
import sys

os.set_blocking(sys.stdout.fileno(), True)
from pathlib import Path
from playwright.sync_api import sync_playwright

APP = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()
WORK = [["gold",12,"vein","gold_void"],["void",15,"block","void"],["water",30,"layer","water"],["mine",30,"block","gold_void"],["arch",5,"block","void"],["utility",4,"block","void"],["fracture",25,"vein","void"],["bedrock",10,"layer","gold_void"],["subsidence",20,"block","void"],["seawater",20,"layer","water"],["seepage",10,"block","water"],["landfill",8,"layer","water"],["slide",15,"layer","water"],["quarry",12,"layer","gold_void"],["clay",12,"layer","water"],["agri",2,"layer","water"],["road",4,"layer","gold_void"],["tank",3,"block","void"],["grout",8,"block","void"],["thermal",40,"vein","water"],["earthing",5,"layer","water"],["corrosion",3,"layer","water"]]
OPEN = "getComputedStyle(document.getElementById('splashActions')).display!='none'"
STATE = "[S.preset,S.targetDepthM,S.scen,S.arr,S.readings.length]"
SIZES = [(1280,720), (1366,768), (1920,1080), (390,844)]


def preview(page, name):
    # Only the chooser in a fresh offline context with synthetic data.
    image = page.locator('.work-menu').screenshot(type='jpeg', quality=62)
    data = base64.b64encode(image).decode('ascii')
    for i in range(0, len(data), 3000):
        print('MENU53', name, i, data[i:i+3000], flush=True)


def check(browser, size, lang):
    print('testing', size, lang, flush=True)
    ctx = browser.new_context(viewport=dict(zip(('width','height'), size)))
    pg = ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)[:200]))
    pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
    pg.goto(APP)
    pg.wait_for_function(OPEN, timeout=60000)
    assert pg.locator('#bootPct').text_content().strip() == '100%'
    pg.evaluate("l=>{enterApp('new_gps');HELP.set({on:false});setLanguage(l)}", lang)
    pg.wait_for_timeout(800)
    pg.evaluate("document.querySelector('[data-help-key=workTypes]').click()")
    pg.wait_for_selector('.work-menu')
    assert pg.locator('[data-work]').count() == 22
    assert pg.evaluate("document.querySelector('.work-menu').scrollWidth <= document.querySelector('.work-menu').clientWidth+1")
    if size == (1366,768) and lang == 'ar':
        preview(pg, lang)
    for key, depth, shape, model in WORK:
        pg.evaluate("()=>{if(!S.openModalId)openModal('workTypes')}")
        btn = pg.locator('[data-work="'+key+'"]')
        btn.focus()
        btn.press('Enter')
        got = pg.evaluate(STATE)
        expected = 'wenner' if key in ('earthing','corrosion') else ('schlum' if shape == 'layer' else 'dipole')
        assert got[:4] == [key,depth,model,expected], (key,got)
        count = pg.evaluate("arrayQuads(S.arr,S.count).filter(q=>q.z*spM()<=Math.max(1.15*S.targetDepthM,.6*spM())).length")
        assert got[-1] == count > 0, (got,count)
        assert pg.evaluate('maxReachM()') >= depth - 1e-6
        if depth <= 4: assert pg.evaluate('S.unit') == 'cm'
        assert pg.evaluate("()=>{S.preset=null;S.targetDepthM=1;return restoreLastSession()}")
        assert pg.evaluate(STATE) == got, key
    pg.evaluate("saveLastSession()")
    pg.reload()
    pg.wait_for_function(OPEN, timeout=60000)
    assert pg.evaluate(STATE) == got
    pg.evaluate("enterApp('resume')")
    pg.wait_for_timeout(500)
    pg.evaluate("openModal('workTypes')")
    pg.locator('[data-help-key=workFull]').click()
    assert pg.evaluate('S.arr') == 'full_matrix'
    pg.evaluate("applySplashPreset('gold',null,true);selScen.value='water';selScen.dispatchEvent(new Event('change',{bubbles:true}))")
    assert pg.evaluate("S.preset===null && !document.querySelector('[data-sp-mode=gold].on')")
    pg.evaluate("selCount.value='48';rebuildSurvey();chooseWork('gold')")
    assert pg.evaluate("S.count===48 && S.arr===recommendWork(SP_PRESETS.gold).arr")
    assert pg.evaluate("Object.values(SP_PRESETS).filter(p=>p.shape!=='layer' && recommendWork(p).arr==='wenner_beta').length") >= 5
    before = pg.evaluate(STATE)
    pg.evaluate("S.scanIdx=1;chooseWork('water');chooseWork('full_matrix')")
    assert pg.evaluate(STATE) == before
    assert not errors, errors[:3]
    ctx.close()


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for size in SIZES:
        for lang in ('ar','en'):
            check(browser, size, lang)
    browser.close()
