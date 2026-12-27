"""The drawing under the map after a square is finished, and «عزل» (Isolate) with nothing to show: python3 tests/square_view.py
1. All lines saved: the 3D block is the whole square and stays so after windows and settings pages, and after reopening. 2. The 2D section names its line.
3. Isolate with no body that stands out says why, in 17 languages; without Isolate the colours are there. 4. No ring where nothing stands out. Exit code 1 = failed."""
import asyncio, os, sys
from playwright.async_api import async_playwright
APP = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')); bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info, flush=True)
    if not ok: bad.append(name)
SPY = """()=>{window.T=[];const f=CanvasRenderingContext2D.prototype.fillText;CanvasRenderingContext2D.prototype.fillText=function(t,...a){if(this.canvas.id==='miniSecCanvas')T.push(L10N.txt(String(t)));return f.call(this,t,...a)};const e=CanvasRenderingContext2D.prototype.ellipse;window.R=[];CanvasRenderingContext2D.prototype.ellipse=function(...a){if(this.canvas.id==='miniSecCanvas')R.push(this.strokeStyle);return e.apply(this,a)};const g=drawGrid3D;window.G=0;window.drawGrid3D=drawGrid3D=function(...a){G++;return g(...a)}}"""
COL = """()=>{T.length=0;R.length=0;G=0;drawMiniSection();const c=miniSecCanvas,d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=0;i<d.length;i+=4)if(Math.max(d[i],d[i+1],d[i+2])-Math.min(d[i],d[i+1],d[i+2])>90)n++;return {n:n/(c.width*c.height),t:T.join(' | '),g:G,r:R.join()}}"""
DONE = """()=>{const g=S.grid;for(let i=0;i<g.n;i++){gridGoto(i);S.electrodes.forEach(e=>e.checked=true);S.scanIdx=S.readings.length;gridSaveLine()}}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for W, H in ((1280, 720), (1366, 768), (1920, 1080)):
            c = await b.new_context(viewport={'width': W, 'height': H}); pg = await c.new_page(); err = []; pg.on('pageerror', lambda e: err.append(str(e))); ev = pg.evaluate; t = f'{W}x{H}'
            await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
            async def boot():
                await pg.goto(APP); await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
            await boot(); await ev("enterApp('new_gps');HELP.set({on:false})"); await ev(SPY)
            await ev("S.spacingVal=1;inpSpacing.value=1;gridApply('on',true);gridApply('n',7);gridApply('w',12)")
            await ev("()=>{gridGoto(0);S.electrodes.forEach(e=>e.checked=true);S.scanIdx=S.readings.length;gridSaveLine();setMiniMode('3d')}"); r = await ev(COL); check(f'{t}: a square not finished shows the current line', r['g'] == 0, r)
            await ev(DONE); r = await ev(COL); check(f'{t}: all lines saved: the whole square in 3D, with its colours', r['g'] == 1 and await ev("S.miniMode==='3d'") and r['n'] > .015, r)
            for w in ("openModal('tbl')", "openModal('crv')", "openModal('files')", "openSettings('home')", "openSettings('ctl')", "openSettings('sound')", "openModal('grid')", "openModal('ai_report')"):
                await ev(w); await pg.wait_for_timeout(150); await ev("closeModal(true)"); await pg.wait_for_timeout(120); r = await ev(COL)
                if r['g'] != 1: check(f'{t}: still the whole square after {w}', False, r)
            check(f'{t}: still the whole square after other windows and pages', (await ev(COL))['g'] == 1)
            await ev("setMiniMode('2d')"); r = await ev(COL); check(f'{t}: the 2D section names its line', '7' in r['t'] and 'مقطع الخط' in r['t'], r['t'])
            q = await ev("[shownRho(.64,.44),shownRho(.34,.36)]"); check(f'{t}: a ring only where the section stands out', ('#fde047' in r['r']) == (q[0] >= 900) and ('#38bdf8' in r['r']) == (q[1] <= 48), (q, r['r']))
            await ev("()=>{const g=S.grid;g.lines.forEach(l=>l.forEach(d=>d.rho=100));g.vol=null;S.isoOnly=true;setMiniMode('3d')}"); r = await ev(COL); check(f'{t}: Isolate with nothing to show says why (square)', 'العزل مفعّل' in r['t'], r)
            await ev("S.isoOnly=false"); r = await ev(COL); check(f'{t}: the colours come back without Isolate', 'العزل' not in r['t'] and r['n'] > .015, r)
            await ev("S.isoOnly=true;setMiniMode('2d');window._e=evalSubsurface;window.evalSubsurface=evalSubsurface=()=>100"); r = await ev(COL); check(f'{t}: the same in the 2D section', 'العزل مفعّل' in r['t'], r)
            if W == 1366:
                for l in 'ar en fr es de tr ru zh ja ko pt it nl pl id uk vi'.split():
                    await ev("l=>setLanguage(l)", l); r = await ev(COL); ar = any('\u0600' <= x <= '\u06ff' for x in r['t'])
                    check(f'note and line in {l}', ar == (l == 'ar') and '7' in r['t'], r['t'])
                await ev("setLanguage('ar')")
            await ev("window.evalSubsurface=evalSubsurface=_e;S.isoOnly=false;setMiniMode('3d');saveLastSession()"); await boot(); await ev("enterApp('resume')"); await pg.wait_for_timeout(900); await ev("HELP.set({on:false})"); await ev(SPY); r = await ev(COL); check(f'{t}: the whole square after reopening', r['g'] == 1, r)
            await ev("setMiniMode('2d')"); await ev("gridApply('on',false)"); await ev("()=>{selScen.value='gold_void';rebuildSurvey(false);S.scanIdx=S.readings.length}"); r = await ev(COL); check(f'{t}: a single line keeps its two rings', '#fde047' in r['r'] and '#38bdf8' in r['r'] and 'مقطع الخط' not in r['t'], r['t'])
            check(f'{t}: no page errors', not err, err); await c.close()
        await b.close()
if __name__ == '__main__':
    asyncio.run(main()); print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
