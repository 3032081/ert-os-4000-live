"""Item 15: Check text clipping / overflow across ALL supported UI languages at 1366x768 in both 3D and 2D looks.
Outputs a Markdown table: Language | Look | Place | Text | Overflow (px).
Does NOT modify index.html; exits non-zero if clipped text is detected.
"""
import asyncio
import pathlib
import sys
from playwright.async_api import async_playwright

APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
LOOKS = ['3d', '2d']
PLACES = [
    ('screen', 'map'),
    ('screen', 'ground'),
    ('settings', 'home'),
    ('modal', 'mcu'),
    ('modal', 'grid'),
    ('modal', 'rc'),
    ('modal', 'about'),
]

MAP_STUB = r"""(()=>{const V={getContainer:()=>document.getElementById('map'),getCanvas:()=>document.createElement('canvas'),getElement:()=>document.createElement('div'),project:()=>({x:100,y:100}),unproject:()=>({lng:31,lat:31}),getZoom:()=>15,getPitch:()=>0,getBearing:()=>0,getLngLat:()=>({lng:31,lat:31}),getCenter:()=>({lng:31,lat:31}),getSource:()=>undefined,getLayer:()=>undefined};
class C{constructor(){return P}} const P=new Proxy({},{get:(t,k)=>k==='then'||typeof k==='symbol'?undefined:(V[k]||(()=>P))});window.maplibregl=new Proxy({},{get:()=>C});})();window.qrcode=()=>({addData(){},make(){},createSvgTag:()=>'',createImgTag:()=>''});"""

OVERFLOW_JS = r"""(scopeSel) => {
  const root = document.querySelector(scopeSel);
  if (!root) return [];
  const isModal = scopeSel !== 'body';
  const found = [];
  const seen = new Set();
  const sel = 'button, button span, button b, .card-h, .ttl, h1, h2, h3, .pill, .badge, label, th, #modalTitle';

  for (const el of root.querySelectorAll(sel)) {
    const st = getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) < 0.05) continue;
    if (!el.offsetParent && st.position !== 'fixed') continue;
    if (!isModal && el.closest('#modalBg:not(.open), .drawer:not(.open), #aiSearchModal:not(.show), #splash')) continue;
    if (el.closest('.b3-wrap, .b3')) {
      // For 3D ball buttons check label text directly
      if (el.tagName === 'BUTTON' && el.querySelector('span, b')) continue;
    }
    const r = el.getBoundingClientRect();
    if (r.width < 8 || r.height < 8) continue;
    const txt = (el.textContent || '').replace(/\s+/g, ' ').trim();
    if (!txt) continue;

    const clipsX = st.overflowX === 'hidden' || st.overflowX === 'clip' || st.textOverflow === 'ellipsis' || el.tagName === 'BUTTON';
    const extra = Math.ceil(el.scrollWidth - el.clientWidth);
    if (clipsX && extra > 3) {
      const key = `${el.id || el.tagName}|${txt.slice(0, 35)}`;
      if (seen.has(key)) continue;
      seen.add(key);
      found.push({
        id: el.id || el.tagName.toLowerCase(),
        text: txt.slice(0, 50).replace(/\|/g, '/'),
        overflowPx: extra
      });
    }
  }
  return found;
}"""


async def main():
    rows = []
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
        await page.wait_for_function("() => typeof enterApp === 'function' && typeof setLanguage === 'function' && typeof LANG_CC === 'object'", timeout=25000)
        langs = await page.evaluate("() => Object.keys(LANG_CC)")
        await page.evaluate("() => { enterApp('new_gps'); if (window.S && S.readings.length > 8) S.scanIdx = 8; }")
        await page.wait_for_timeout(300)

        for look in LOOKS:
            await page.evaluate("(l) => LOOK.set(l)", look)
            await page.wait_for_timeout(120)
            for lang in langs:
                await page.evaluate("(code) => { try { closeModal(true); } catch (_) {} setLanguage(code); }", lang)
                await page.wait_for_timeout(70)
                for kind, target in PLACES:
                    if kind == 'screen':
                        await page.evaluate("(s) => { try { closeModal(true); } catch (_) {} setScreen(s); }", target)
                        scope = 'body'
                        place_lbl = f'screen:{target}'
                    elif kind == 'settings':
                        await page.evaluate("(sp) => { if (window.S) S.settingsPage = sp; openModal('settings'); }", target)
                        scope = '#modalBg.open .modal'
                        place_lbl = f'settings:{target}'
                    else:
                        await page.evaluate("(m) => openModal(m)", target)
                        scope = '#modalBg.open .modal'
                        place_lbl = f'modal:{target}'
                    await page.wait_for_timeout(60)
                    clips = await page.evaluate(OVERFLOW_JS, scope)
                    for c in clips:
                        rows.append((lang, look.upper(), f'{place_lbl} ({c["id"]})', c['text'], c['overflowPx']))

        await browser.close()

    print(f'=== Item 15: lang_overflow.py ({len(langs)} languages x 2 looks, {len(rows)} clipped text items, {len(page_errors)} page errors) ===')
    if rows:
        print('| اللغة | المظهر | المكان | النص | الزيادة (px) |')
        print('|---|---|---|---|---|')
        for r in sorted(rows, key=lambda x: -x[4])[:150]:
            print(f'| `{r[0]}` | {r[1]} | `{r[2]}` | {r[3]} | +{r[4]}px |')
        if len(rows) > 150:
            print(f'... and {len(rows) - 150} more items truncated.')
    if page_errors:
        print('Page errors:', page_errors[:5])

    if rows or page_errors:
        print(f'FAIL: Detected {len(rows)} clipped text item(s) across languages and {len(page_errors)} page error(s).')
        sys.exit(1)

    print(f'PASS: Zero clipped text across all {len(langs)} languages in both 3D and 2D looks.')


if __name__ == '__main__':
    asyncio.run(main())
