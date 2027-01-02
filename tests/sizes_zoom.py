"""Item 14: Test 4 desktop viewport sizes x 3 UI zoom levels (100%, 125%, 150%) across all 3 screens and key modals.
Checks that no visible button is clipped, outside viewport, or covered by another element.
Reports all detected defects in a Markdown table without modifying index.html.
Exits non-zero if any defects are detected.
"""
import asyncio
import pathlib
import sys
from playwright.async_api import async_playwright

APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
SIZES = [(1280, 720), (1366, 768), (1536, 864), (1920, 1080)]
ZOOMS = ['100', '125', '150']
SCREENS = ['map', 'black', 'ground']
MODALS = [
    ('settings', 'home'),
    ('settings', 'screen'),
    ('settings', 'scan'),
    ('mcu', ''),
    ('grid', ''),
    ('ai_report', ''),
    ('tomo', ''),
    ('files', ''),
    ('about', ''),
]

MAP_STUB = r"""(()=>{const V={getContainer:()=>document.getElementById('map'),getCanvas:()=>document.createElement('canvas'),getElement:()=>document.createElement('div'),project:()=>({x:100,y:100}),unproject:()=>({lng:31,lat:31}),getZoom:()=>15,getPitch:()=>0,getBearing:()=>0,getLngLat:()=>({lng:31,lat:31}),getCenter:()=>({lng:31,lat:31}),getSource:()=>undefined,getLayer:()=>undefined};
class C{constructor(){return P}} const P=new Proxy({},{get:(t,k)=>k==='then'||typeof k==='symbol'?undefined:(V[k]||(()=>P))});window.maplibregl=new Proxy({},{get:()=>C});})();window.qrcode=()=>({addData(){},make(){},createSvgTag:()=>'',createImgTag:()=>''});"""

AUDIT_JS = r"""(scopeSel) => {
  const root = document.querySelector(scopeSel);
  if (!root) return [];
  const W = window.innerWidth, H = window.innerHeight;
  const issues = [];
  const isModalScope = scopeSel !== 'body';
  const modalBox = isModalScope ? root.getBoundingClientRect() : null;
  const modalBody = isModalScope ? document.getElementById('modalBody') : null;
  const bodyBox = modalBody ? modalBody.getBoundingClientRect() : null;

  function scrollAncestor(el) {
    let p = el.parentElement;
    while (p && p !== document.body && p !== document.documentElement) {
      const ps = getComputedStyle(p);
      if ((ps.overflowY === 'auto' || ps.overflowY === 'scroll') && p.scrollHeight > p.clientHeight + 2) return p;
      p = p.parentElement;
    }
    return null;
  }

  for (const el of root.querySelectorAll('button')) {
    const st = getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) < 0.05) continue;
    if (!el.offsetParent && st.position !== 'fixed') continue;
    if (!isModalScope && el.closest('#modalBg:not(.open), .drawer:not(.open), #aiSearchModal:not(.show), #splash')) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 4 || r.height < 4) continue;
    const sp = scrollAncestor(el);
    const spBox = sp ? sp.getBoundingClientRect() : null;
    // Skip items currently scrolled outside their vertical scroll container viewport
    if (spBox && (r.top < spBox.top + 1 || r.bottom > spBox.bottom - 1)) continue;

    const label = (el.id ? '#' + el.id : '') + ' ' + (el.textContent || el.getAttribute('aria-label') || el.title || '').replace(/\s+/g, ' ').trim().slice(0, 32);

    // 1. Viewport clipping (always check horizontal; check vertical for non-scrolling chrome/modals)
    if (r.left < -1.5 || r.right > W + 1.5 || (!spBox && (r.top < -1.5 || r.bottom > H + 1.5))) {
      issues.push({ kind: 'viewport-clip', label: label.trim(), detail: `rect(${Math.round(r.left)},${Math.round(r.top)},${Math.round(r.right)},${Math.round(r.bottom)}) vs ${W}x${H}` });
      continue;
    }

    // 2. Modal container clipping (horizontal)
    if (modalBox && (r.left < modalBox.left - 2 || r.right > modalBox.right + 2)) {
      issues.push({ kind: 'modal-clip', label: label.trim(), detail: `x[${Math.round(r.left)}..${Math.round(r.right)}] outside modal[${Math.round(modalBox.left)}..${Math.round(modalBox.right)}]` });
      continue;
    }

    // 3. Internal text horizontal overflow clip
    if ((st.overflowX === 'hidden' || st.overflowX === 'clip') && el.scrollWidth > el.clientWidth + 3) {
      issues.push({ kind: 'text-clip', label: label.trim(), detail: `scrollWidth=${el.scrollWidth} > clientWidth=${el.clientWidth} (+${el.scrollWidth - el.clientWidth}px)` });
    }

    // 4. Covered/occluded at button center
    const cx = Math.min(W - 1, Math.max(1, r.left + r.width / 2));
    const cy = Math.min(H - 1, Math.max(1, r.top + r.height / 2));
    const hit = document.elementFromPoint(cx, cy);
    if (hit && hit !== el && !el.contains(hit) && !hit.contains(el)) {
      const hr = hit.getBoundingClientRect();
      if (hr.width > 4 && hr.height > 4) {
        const hitName = (hit.tagName || '') + (hit.id ? '#' + hit.id : '') + (hit.className && typeof hit.className === 'string' ? '.' + hit.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
        issues.push({ kind: 'covered', label: label.trim(), detail: `covered by ${hitName}` });
      }
    }
  }
  return issues;
}"""


async def main():
    defects = []
    checks = 0
    page_errors = []

    async with async_playwright() as p:
        browser = await p.chromium.launch()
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

        await page.goto(APP, wait_until='domcontentloaded')
        await page.wait_for_function("() => typeof enterApp === 'function' && typeof SCR !== 'undefined'", timeout=25000)
        await page.evaluate("() => { enterApp('new_gps'); if (window.S && S.readings.length > 8) S.scanIdx = 8; }")
        await page.wait_for_timeout(350)

        for w, h in SIZES:
            await page.set_viewport_size({'width': w, 'height': h})
            for z in ZOOMS:
                eff_ui = await page.evaluate("""(z) => {
                  try { closeModal(true); } catch (_) {}
                  SCR.set({ ui: z });
                  return Math.round(SCR.ui() * 100);
                }""", z)
                await page.wait_for_timeout(120)

                # 3 Main screens
                for scr in SCREENS:
                    await page.evaluate("""(s) => {
                      try { closeModal(true); } catch (_) {}
                      setScreen(s);
                    }""", scr)
                    await page.wait_for_timeout(140)
                    checks += 1
                    found = await page.evaluate(AUDIT_JS, 'body')
                    for it in found:
                        defects.append((f'{w}x{h}', f'{z}% (eff {eff_ui}%)', f'screen:{scr}', it['label'], it['kind'], it['detail']))

                # Key modals (on map screen)
                await page.evaluate("() => setScreen('map')")
                for mid, sub in MODALS:
                    await page.evaluate("""([mid, sub]) => {
                      try { closeModal(true); } catch (_) {}
                      if (mid === 'settings' && typeof openSettings === 'function') openSettings(sub || 'home');
                      else openModal(mid);
                    }""", [mid, sub])
                    await page.wait_for_timeout(120)
                    checks += 1
                    found = await page.evaluate(AUDIT_JS, '#modalBg.open .modal')
                    place = f'settings:{sub}' if sub else f'modal:{mid}'
                    for it in found:
                        defects.append((f'{w}x{h}', f'{z}% (eff {eff_ui}%)', place, it['label'], it['kind'], it['detail']))

        await browser.close()

    # Deduplicate exact identical rows
    seen = set()
    uniq = []
    for row in defects:
        if row not in seen:
            seen.add(row)
            uniq.append(row)

    print(f'=== Item 14: sizes_zoom.py ({checks} viewport/zoom/view checks, {len(page_errors)} page errors, {len(uniq)} defects) ===')
    if uniq:
        print('| المقاس | حجم الواجهة | الشاشة/النافذة | الزر | النوع | التفاصيل |')
        print('|---|---|---|---|---|---|')
        for r in uniq[:120]:
            print(f'| {r[0]} | {r[1]} | `{r[2]}` | {r[3]} | `{r[4]}` | {r[5]} |')
        if len(uniq) > 120:
            print(f'... and {len(uniq) - 120} more defects truncated.')
    if page_errors:
        print('Page errors:', page_errors[:5])

    if uniq or page_errors:
        print(f'FAIL: Found {len(uniq)} clipped/covered button defect(s) and {len(page_errors)} page error(s).')
        sys.exit(1)

    print('PASS: Zero clipped or covered buttons across all sizes, zooms, screens, and modals.')


if __name__ == '__main__':
    asyncio.run(main())
