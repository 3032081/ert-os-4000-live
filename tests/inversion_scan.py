"""The survey calculated from the equations (REAL in index.html): python3 tests/inversion_scan.py
1. Off by default, and the old survey unchanged after on and off. 2. Readings of the survey against the image series of two layers. 3. Section, targets and misfit from
   the readings alone. 4. Pseudosection and no misfit before the end. 5. Readings left out, lines it is not made for, reopening, link. 6. Texts in 16 languages, exports, report.
Method, sources and limits: docs/science/inversion-scan.md. Exit code 1 = failed."""
import asyncio, math, re, sys
from playwright.async_api import async_playwright
from forward_model import APP, layers, app
bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, info if not ok or len(str(info)) < 300 else '', flush=True)
    if not ok: bad.append(name)
FULL = "()=>{S.scanIdx=S.readings.length;updateQualityBar()}"
SET = "([n,k,c])=>{selCount.value=n;selArray.value=k;selScen.value=c;rebuildSurvey(false)}"
STATE = "()=>JSON.stringify([S.readings,S.scanIdx,_buildRes2dinvDat('t'),_buildSurferDat(),runAiInterpretation(),[.2,.5,.64].map(x=>shownRho(x,.44))])"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1366, 'height': 768}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
        async def boot(u=APP):
            await pg.goto(u); await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'||splashScreen.classList.contains('hidden')", timeout=30000)
        ev = pg.evaluate
        async def finish(): await ev(FULL); await pg.wait_for_function("!!REAL.done()", timeout=120000); await pg.wait_for_timeout(50)
        await boot(); await ev("enterApp('new_gps')"); await ev(SET, ['16', 'full_matrix', 'gold_void']); await ev(FULL)
        old = await ev(STATE); check('off by default: readings and section of the present method', await ev("!REAL.isOn()&&!S.readings.real&&REAL.caption()===''&&shownRho(.6,.4)===evalSubsurface(.6,.4)&&!localStorage.getItem('ert_os_real_v1')&&buildSimulationShareUrl({}).length>0"))
        await ev("REAL.set(true)"); await pg.wait_for_function("!!REAL.done()"); o = await ev("[S.scanIdx,S.readings.length,JSON.parse(localStorage.getItem('ert_os_real_v1'))]"); check('switched on: the progress of the survey stays', o[0] == o[1] and o[2] == 1, o)
        await ev("REAL.set(false)"); check('switched off: everything as before, to the last digit', await ev(STATE) == old)
        await ev("closeModal(true);openSettings('ctl');btnReal.click();closeModal(true)")
        # readings: two layers in place of the ground of the program
        h = await ev('FWD.mesh(16,4).z[7]') # a sharp border must lie on the mesh; between two nodes at 1.5 spacings it adds about 5% (docs/science/inversion-scan.md)
        for k in ('full_matrix', 'pole_dipole'):
            r = await ev("""([k,h])=>{const g=evalSubsurface;let q;try{window.evalSubsurface=evalSubsurface=(x,z)=>z*effDepth()/spM()<h?100:500;selArray.value=k;S.spacingVal+=.25;inpSpacing.value=S.spacingVal;rebuildSurvey(false);q=S.readings.map(d=>[[d.a,d.b,d.m,d.n],d.rho,d.v,d.i,d.k])}finally{window.evalSubsurface=evalSubsurface=g}return q}""", [k, h])
            L = layers(100, 500, h); e = [abs(x / app(q, L) - 1) for q, x, *_ in r]; rms = math.sqrt(sum(v * v for v in e) / len(e)); check(f'{k}: readings of the survey = image series of two layers, within the noise of 1.6%', rms < .02 and max(e) < .04, f'{len(e)} readings, RMS {rms:.2%}, largest {max(e):.2%}')
            check('  voltage, current and K agree with the reading', all(abs(v / i * K / x - 1) < .01 for _, x, v, i, K in r))
        await ev("S.spacingVal+=.25;inpSpacing.value=S.spacingVal;rebuildSurvey(false)")
        WANT = {'gold_void': [('void', .64, .44), ('water', .34, .36)], 'void': [('void', .5, .42)], 'water': [('water', .52, .5)]}
        for c, w in WANT.items():
            for k in ('full_matrix', 'dipole'):
                await ev(SET, ['16', k, c]); await finish(); r = await ev("()=>{const a=runAiInterpretation(),o=REAL.cur(),D=effDepth(),L=gridLen();return {t:a.anomalies.map(t=>[t.kind,t.x/L,t.z/D,t.rho,t.conf,t.lat]),rms:a.rmsPct,r:o.rms,e:o.err*100,txt:a.summary+a.recommendations.join(' '),same:REAL.cur()===S.readings.real}}")
                hit = [any(t[0] == h and abs(t[1] - x) < .1 and abs(t[2] - z) < .35 for t in r['t']) for h, x, z in w]
                check(f'{c}, {k}: its bodies and no other', all(hit) and len(r['t']) == len(w), r['t']); check('  misfit from the readings, the same in the report, near the noise', abs(r['rms'] - r['r']) < .06 and .5 * r['e'] < r['r'] < 1.3 * r['e'], (r['rms'], r['r'], r['e']))
                check('  no name of a material and no invented confidence', not re.search('فراغ|تجويف|مياه|ذهب|صخر', r['txt']) and all(t[4] == '—' for t in r['t']))
        r = await ev("""()=>{const a=INV.run({N:16,quads:S.readings.map(d=>[d.a,d.b,d.m,d.n]),rhoa:S.readings.map(d=>d.rho),err:REAL.cur().err,per:2}),o=REAL.cur().sec;return a.rho.every((v,i)=>v===o.rho[i])}"""); check('the section needs the readings only', r)
        # before the end
        r = await ev("""()=>{selScen.value='void';selArray.value='full_matrix';rebuildSurvey(false);const n=S.readings.length,o={};S.scanIdx=n>>1;updateQualityBar();drawMiniSection();const a=runAiInterpretation();o.cap=REAL.caption();o.rms=ftRms.textContent;o.t=a.anomalies.length;o.m=REAL.marks().length;o.pred=S.readings.every(d=>d.pred===null);
          const m=S.readings.slice(0,n>>1).map(d=>d.rho),v=[];for(let x=.05;x<1;x+=.1)for(let z=.02;z<1;z+=.1)v.push(shownRho(x,z));o.in=v.every(q=>q>=Math.min(...m)*.999&&q<=Math.max(...m)*1.001);o.bad=/NaN|undefined|null/.test(buildAiReportHtml({},a).replace(/data:image[^"]*/g,''));openModal('tbl');o.tbl=/NaN|null|undefined/.test(modalBody.innerHTML);openModal('crv');closeModal(true);S.scanIdx=0;updateQualityBar();updateCalReadout();o.zero=calReadout.textContent;return o}""")
        check('during the scan: the readings themselves, no misfit, no targets', r['cap'] == 'مقطع ظاهري قبل المعالجة' and '—' in r['rms'] and r['t'] == r['m'] == 0 and r['pred'] and r['in'], r); check('  report and table without empty numbers', not r['bad'] and not r['tbl'] and 'NaN' not in r['zero'], r)
        await ev("S.simSpeed=999;startSurveyScan()"); await pg.wait_for_function("!!REAL.done()", timeout=60000); check('a whole scan with its button ends with the section', 'مقطع محسوب' in await ev("REAL.caption()"))
        r = await ev("()=>{const i=S.readings.findIndex(d=>d.a>4);S.readings[i].active=false;const was=REAL.cur().sec;updateQualityBar();return [i,!!REAL.done(),was.used]}"); await pg.wait_for_function("!!REAL.done()"); u = await ev("i=>[REAL.cur().sec.used,S.readings[i].pred]", r[0]); check('a reading left out in the table: calculated again without it', not r[1] and u[0] == r[2] - 1 and u[1] is None, (r, u))
        # lines it is not made for
        r = await ev("""()=>{const o={};for(const n of ['4','8','64','96']){selCount.value=n;rebuildSurvey(false);o[n]=!!REAL.cur()}selCount.value='16';rebuildSurvey(false);setBendAmp(8);startSurveyScan();o.bent=!!REAL.cur();S.scanning=false;S.scanIdx=0;setBendAmp(0);startSurveyScan();o.straight=!!REAL.cur();S.scanning=false;S.scanIdx=0;gridApply('on',true);o.grid=!!REAL.cur();gridApply('on',false);o.back=!!REAL.cur();return o}""")
        check('8 to 64 electrodes, straight line, no square; the others stay on the present method', r == {'4': False, '8': True, '64': True, '96': False, 'bent': False, 'straight': True, 'grid': False, 'back': True}, r)
        await ev(SET, ['16', 'full_matrix', 'gold_void']); r = await ev("()=>{S.scanIdx=5;const i=S.scanIdx;REAL.set(false);const o=REAL.isOn();S.scanIdx=0;updateQualityBar();closeModal(true);return o}"); check('not changed in the middle of a survey', r)
        await ev(SET, ['8', 'full_matrix', 'void']); await finish(); check('8 electrodes give a section', await ev("REAL.cur().sec.used>10"))
        # reopening, link
        await ev(SET, ['16', 'full_matrix', 'gold_void']); await finish(); a = await ev("()=>{S.unsaved=true;saveLastSession();return [S.readings.map(d=>d.rho),REAL.cur().sec.rho,buildSimulationShareUrl({})]}")
        await boot(); await ev("enterApp('resume')"); await pg.wait_for_function("!!REAL.done()", timeout=60000); check('after closing and opening: same readings, same section', await ev("[S.readings.map(d=>d.rho),REAL.cur().sec.rho]") == a[:2])
        await ev("REAL.set(false);closeModal(true)"); link = APP + a[2][a[2].index('?'):]; await boot(link); await pg.wait_for_function("!!REAL.done()", timeout=60000); check('link of the report: the same section, and the setting of that computer stays off', await ev("REAL.cur().sec.rho") == a[1] and not await ev("localStorage.getItem('ert_os_real_v1')"))
        await boot(); await ev("enterApp('new_gps')"); check('  and off again at the next opening', not await ev("REAL.isOn()")); await ev("REAL.set(true)"); await ev(SET, ['16', 'full_matrix', 'gold_void']); await finish()
        # exports and texts
        r = await ev("()=>{const k=_buildSurveyKmlStr('t',runAiInterpretation()),t=_buildUniversalTxt({},runAiInterpretation()),d=_buildRes2dinvDat('t').split('\\r\\n');return [k,t,S.readings.every((q,i)=>d[9+i].endsWith(q.rho.toFixed(3)))]}"); check('exports: calculated readings, simulation mark, no material', r[2] and all('higher-than-around' in x and 'void' not in x and 'SIMULATION' in x for x in r[:2]))
        base = None
        for l in 'ar en fr es de tr ru zh ja ko pt it nl pl id uk vi'.split():
            r = await ev("""async l=>{setLanguage(l);openSettings('ctl');await new Promise(r=>setTimeout(r,120));const c=realCard,o={card:c.innerText,wide:c.scrollWidth>c.clientWidth+1,btn:btnReal.scrollWidth>btnReal.clientWidth+1};closeModal(true);
              const d=document.createElement('div'),a=runAiInterpretation();d.innerHTML=L10N.html(buildAiReportHtml({},a));const P=[...d.querySelectorAll('.rep-page')];o.sim=P.every(p=>p.querySelector('.rep-sim'));o.rep=[1,4,8].map(i=>P[i].querySelector('.rep-box').textContent+[...P[i].querySelectorAll('.gold')].map(e=>e.textContent).join(' '));o.lab=a.anomalies.map(t=>L10N.txt(t.label));o.cap=L10N.txt(REAL.caption());o.st=L10N.txt('✅ اكتمل حساب المقطع من القراءات — متوسط الخطأ 1.6%، وعدد الأهداف 2');o.run=L10N.txt('جاري حساب المقطع — الخطوة 3');o.max=REAL.words(1,2,3,4).summary;return o}""", l)
            t = ' '.join([r['card'], *r['rep'], *r['lab'], r['cap'], r['st'], r['run']]); base = r if l == 'en' else base
            ok = not r['wide'] and not r['btn'] and r['sim'] and not re.search('NaN|undefined|null', t)
            if l != 'ar': ok = ok and not re.search('[\u0600-\u06ff]', t) and '1.6' in r['cap'] and '3' in r['run']
            if l not in ('ar', 'en'): ok = ok and all(x != y for x, y in zip([r['card'], *r['rep'], *r['lab'], r['cap'], r['st'], r['run']], [base['card'], *base['rep'], *base['lab'], base['cap'], base['st'], base['run']]))
            check(f'texts of the setting and the report ({l})', ok, [r['wide'], r['btn'], re.findall('.{0,20}[\u0600-\u06ff].{0,30}', t)[:4] if l != 'ar' else '', t[:1500]])
        # both sentences about the bodies name what is compared: the resistivity (a body "twice as different" from the ground says nothing)
        WORD = dict(ar='مقاومت', en='resistivity', fr='résistivité', es='resistividad', de='spezifische', tr='özdirenci', ru='удельное сопротивление', zh='电阻率', ja='比抵抗', ko='비저항', pt='resistividade', it='resistività', nl='soortelijke weerstand', pl='oporno', id='resistivitas', uk='питомий опір', vi='điện trở suất')
        for l, w in WORD.items():
            r = await ev("l=>{setLanguage(l);return ['عدد الأجسام التي تختلف مقاومتها عن الأرض المجاورة لها في المقطع المحسوب: 2.','لم يظهر في المقطع المحسوب جسم تختلف مقاومته عن جواره مرتين أو أكثر. هذا لا يعني أن الأرض خالية: الجسم الصغير أو العميق قد لا يظهر.'].map(t=>L10N.txt(t))}", l)
            check(f'the bodies are compared by their resistivity ({l})', all(w in x.lower() for x in r) and '2' in r[0], r)
        check('no page errors', not err, err); await b.close()
if __name__ == '__main__':
    asyncio.run(main()); print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
