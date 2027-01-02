"""Item 17: Stress test — 128 electrodes + 33-line square grid, followed by 30 screen switches (map -> black -> ground x 10).
Measures CDP JSHeapUsedSize (after explicit HeapProfiler.collectGarbage) and switch duration at every step.
Outputs a Markdown table and asserts zero page errors and no continuous monotonic heap leak.
"""
import asyncio
import pathlib
import sys
import time
from playwright.async_api import async_playwright

APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
MAP_STUB = r"""(()=>{const V={getContainer:()=>document.getElementById('map'),getCanvas:()=>document.createElement('canvas'),getElement:()=>document.createElement('div'),project:()=>({x:100,y:100}),unproject:()=>({lng:31,lat:31}),getZoom:()=>15,getPitch:()=>0,getBearing:()=>0,getLngLat:()=>({lng:31,lat:31}),getCenter:()=>({lng:31,lat:31}),getSource:()=>undefined,getLayer:()=>undefined};
class C{constructor(){return P}} const P=new Proxy({},{get:(t,k)=>k==='then'||typeof k==='symbol'?undefined:(V[k]||(()=>P))});window.maplibregl=new Proxy({},{get:()=>C});})();window.qrcode=()=>({addData(){},make(){},createSvgTag:()=>'',createImgTag:()=>''});"""


async def sample_heap_mb(cdp):
    await cdp.send('HeapProfiler.collectGarbage')
    metrics = await cdp.send('Performance.getMetrics')
    for m in metrics.get('metrics', []):
        if m.get('name') == 'JSHeapUsedSize':
            return m['value'] / (1024 * 1024)
    return 0.0


async def main():
    page_errors = []
    rows = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-webgl'])
        ctx = await browser.new_context(viewport={'width': 1366, 'height': 768})
        page = await ctx.new_page()
        async def offline_route(r):
            u = r.request.url
            if 'maplibre-gl.js' in u:
                await r.fulfill(body=MAP_STUB, content_type='text/javascript')
            elif u.startswith(('file:', 'data:', 'blob:')):
                await r.continue_()
            else:
                await r.abort()
        await page.route('**/*', offline_route)
        page.on('pageerror', lambda e: page_errors.append(str(e)))

        cdp = await ctx.new_cdp_session(page)
        await cdp.send('Performance.enable')
        await cdp.send('HeapProfiler.enable')

        t_load = time.perf_counter()
        await page.goto(APP, wait_until='domcontentloaded')
        await page.wait_for_function("() => typeof enterApp === 'function' && typeof gridApply === 'function'", timeout=25000)
        await page.evaluate("() => enterApp('new_gps')")
        await page.wait_for_timeout(300)
        load_ms = (time.perf_counter() - t_load) * 1000.0

        # Configure 128 electrodes + 33-line square grid
        t_grid = time.perf_counter()
        grid_info = await page.evaluate("""() => {
          const selCnt = document.getElementById('selCount');
          if (selCnt) {
            if (![...selCnt.options].some(o => o.value === '128')) {
              const opt = document.createElement('option');
              opt.value = '128'; opt.textContent = '128';
              selCnt.appendChild(opt);
            }
            selCnt.value = '128';
          }
          const selArr = document.getElementById('selArray');
          if (selArr) selArr.value = 'wenner';
          S.count = 128;
          S.arr = 'wenner';
          gridApply('on', true);
          gridApply('n', 33);
          if (S.readings && S.readings.length > 0) S.scanIdx = S.readings.length;
          return {
            electrodes: S.count,
            gridOn: !!S.grid.on,
            gridLines: S.grid.n,
            readingsPerLine: S.readings.length
          };
        }""")
        await page.wait_for_timeout(250)
        grid_ms = (time.perf_counter() - t_grid) * 1000.0
        base_heap = await sample_heap_mb(cdp)
        print(f'Setup: {grid_info} | load={load_ms:.1f}ms | 128e/33-line setup={grid_ms:.1f}ms | baseline heap={base_heap:.2f} MB')
        assert grid_info['electrodes'] == 128
        assert grid_info['gridOn'] is True
        assert grid_info['gridLines'] == 33

        seq = ['map', 'black', 'ground'] * 10  # 30 screen switches
        heaps = []
        switch_times = []

        for step, scr in enumerate(seq, 1):
            t0 = time.perf_counter()
            await page.evaluate("(s) => setScreen(s)", scr)
            await page.wait_for_timeout(80)
            dt_ms = (time.perf_counter() - t0) * 1000.0
            switch_times.append(dt_ms)
            # Sample GC'd heap every 3 switches (10 evenly spaced samples across 30 switches)
            if step % 3 == 0:
                mb = await sample_heap_mb(cdp)
                heaps.append((step, mb))
                rows.append((step, scr, dt_ms, mb))
            else:
                rows.append((step, scr, dt_ms, None))

        await browser.close()

    print('\n| الخطوة | الشاشة | الزمن (ms) | الذاكرة بعد GC (MB) |')
    print('|---|---|---|---|')
    for step, scr, dt_ms, mb in rows:
        mb_s = f'{mb:.2f}' if mb is not None else '—'
        print(f'| {step} | `{scr}` | {dt_ms:.1f} | {mb_s} |')

    # Leak analysis: compare warm plateau (samples 3..5, after initial caches) vs tail (samples 8..10)
    vals = [m for _, m in heaps]
    early_avg = sum(vals[2:5]) / 3.0
    late_avg = sum(vals[7:10]) / 3.0
    growth_mb = late_avg - early_avg
    max_mb = max(vals)
    # Count strictly consecutive increases across samples 3..10
    inc_steps = sum(1 for a, b in zip(vals[2:], vals[3:]) if b > a + 0.5)
    print(f'\nSummary: early_avg={early_avg:.2f}MB, late_avg={late_avg:.2f}MB, net_growth={growth_mb:+.2f}MB, max={max_mb:.2f}MB, consecutive_rises(>0.5MB)={inc_steps}/7, max_switch={max(switch_times):.1f}ms')

    failures = []
    if page_errors:
        failures.append(f'Page errors ({len(page_errors)}): {page_errors[:5]}')
    # Continuous leak detector: >35 MB net growth from warm plateau to tail AND rising nearly every cycle
    if growth_mb > 35.0 and inc_steps >= 5:
        failures.append(f'Continuous JS heap leak detected: +{growth_mb:.2f} MB across 30 switches ({inc_steps}/7 rising samples)')
    if max_mb > 512.0:
        failures.append(f'Excessive heap usage: {max_mb:.2f} MB > 512 MB')

    if failures:
        for f in failures:
            print('FAIL:', f)
        sys.exit(1)

    print('PASS: 128-electrode 33-line grid + 30 screen switches completed with 0 errors and stable memory.')


if __name__ == '__main__':
    asyncio.run(main())
