"""Item 13: Press every eligible button across all screens, modals, and settings pages in both 3D and 2D looks.
Verifies:
  1. Zero uncaught page errors or console errors on every click.
  2. Equivalent observable effect (modal/screen/settings-page outcome) between 3D and 2D looks.
  3. Explicit documented exclusion list for destructive/exit/print/external buttons.
Runs completely offline using file:// index.html and stdlib + Playwright only.
"""
import asyncio
import json
import pathlib
import re
import sys
from playwright.async_api import async_playwright

APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()

MAP_STUB = r"""(()=>{const V={getContainer:()=>document.getElementById('map'),getCanvas:()=>document.createElement('canvas'),getElement:()=>document.createElement('div'),project:()=>({x:100,y:100}),unproject:()=>({lng:31,lat:31}),getZoom:()=>15,getPitch:()=>0,getBearing:()=>0,getLngLat:()=>({lng:31,lat:31}),getCenter:()=>({lng:31,lat:31}),getSource:()=>undefined,getLayer:()=>undefined};
class C{constructor(){return P}} const P=new Proxy({},{get:(t,k)=>k==='then'||typeof k==='symbol'?undefined:(V[k]||(()=>P))});window.maplibregl=new Proxy({},{get:()=>C});})();window.qrcode=()=>({addData(){},make(){},createSvgTag:()=>'',createImgTag:()=>''});"""

SAFE_DIALOG_STUB = r"""
window.print = () => { window.__printed = (window.__printed || 0) + 1; };
window.alert = () => {};
window.confirm = () => false;
window.prompt = () => null;
window.open = () => null;
Object.defineProperty(navigator, 'geolocation', {
  value: { clearWatch(){}, watchPosition(){ return 1; }, getCurrentPosition(){} }
});
"""

# Explicitly documented exclusions with reasons (required by Item 13)
EXCLUDED_RULES = [
    ('exit_or_power', re.compile(r'closeEntireApp|btnCloseApp|btnCloseSplash|btnWinPower|location\.reload|ERT_DESKTOP\.(quit|power)|powerAction|execPower', re.I),
     'Closes/reloads the application or triggers OS power action'),
    ('destructive_delete_reset', re.compile(r'\b(del|delete|clear|reset|factory|purge|wipe|remove|erase)\b|مسح|حذف|إعادة ضبط|تصفير', re.I),
     'Destructive data deletion, factory reset, or storage wipe'),
    ('print_export_download', re.compile(r'\b(print|export|download|savePdf|installPwa|precache)\b|طباعة|تصدير|تحميل|تثبيت التطبيق|حفظ خريطة', re.I),
     'Triggers browser print dialog, file download, PWA prompt, or bulk tile caching'),
    ('file_picker_or_external_io', re.compile(r'click\(\)|window\.open|mailto:|tel:|wa\.me|github\.com|EXT\.(ask|models)|gSignIn|requestPort|connectMcu|connectUsb|connectBt|scanSerial', re.I),
     'Opens OS file picker, external URL, OAuth/API network call, or hardware serial prompt'),
    ('look_or_lang_mutator', re.compile(r'LOOK\.(set|pick|reset)|setLang\(|applyLang\(|pickLang\(|changeLang\(', re.I),
     'Changes active 2D/3D look or active UI language mid-run'),
]

MAIN_SCREENS = ['map', 'black', 'ground']
SETTINGS_PAGES = [
    'home', 'ctl', 'lang', 'scan', 'screen', 'maps', 'sound', 'help',
    'arrays', 'compat', 'ai_voice_cfg', 'google', 'time', 'lock', 'offline', 'tools',
]
MODALS = [
    'mcu', 'manual', 'files', 'ai_report', 'grid', 'rc', 'tbl', 'crv',
    'about', 'safe', 'update', 'power', 'tomo', 'drill',
]


def exclude_reason(btn):
    blob = ' '.join(filter(None, [btn.get('id', ''), btn.get('onclick', ''), btn.get('text', ''), btn.get('aria', '')]))
    for code, pat, reason in EXCLUDED_RULES:
        if pat.search(blob):
            return f'{code}: {reason}'
    return None


async def collect_buttons(page, scope_selector):
    return await page.evaluate("""(sel) => {
      const root = document.querySelector(sel);
      if (!root) return [];
      const out = [];
      const seen = new Set();
      let idx = 0;
      for (const el of root.querySelectorAll('button')) {
        const st = getComputedStyle(el);
        const r = el.getBoundingClientRect();
        if (st.display === 'none' || st.visibility === 'hidden' || el.disabled || r.width < 4 || r.height < 4) continue;
        if (!el.offsetParent && st.position !== 'fixed') continue;
        // Skip buttons inside closed modals when scanning body
        if (sel === 'body' && el.closest('#modalBg:not(.open), .drawer:not(.open), #aiSearchModal:not(.show), #splash')) continue;
        const id = el.id || '';
        const onclick = el.getAttribute('onclick') || '';
        const text = (el.textContent || '').replace(/\\s+/g, ' ').trim().slice(0, 60);
        const aria = el.getAttribute('aria-label') || el.getAttribute('title') || '';
        const key = id || `${onclick.slice(0, 50)}|${text.slice(0, 30)}`;
        if (seen.has(key)) continue;
        seen.add(key);
        el.dataset.paKey = key;
        out.push({ idx: idx++, key, id, onclick, text, aria });
      }
      return out;
    }""", scope_selector)


async def snapshot_state(page):
    return await page.evaluate("""() => ({
      screen: typeof screenNow === 'function' ? screenNow() : '',
      modalOpen: !!document.querySelector('#modalBg.open'),
      modalId: (window.S && S.openModalId) || '',
      settingsPage: (window.S && S.settingsPage) || '',
      drawerOpen: !!document.querySelector('.drawer.open,#leftDrawer.open'),
      searchOpen: !!document.querySelector('#aiSearchModal.show'),
      look: document.documentElement.dataset.look || ''
    })""")


async def reset_to_context(page, look, kind, target):
    await page.evaluate("""([look, kind, target]) => {
      try { if (window.S) { S.scanning = false; S.checking = false; } if (typeof pauseSurveyScan === 'function' && window.S && S.scanning) pauseSurveyScan(); } catch (_) {}
      try { const am = document.getElementById('aiSearchModal'); if (am && am.classList.contains('show')) am.classList.remove('show'); } catch (_) {}
      try { const dr = document.querySelector('.drawer.open,#leftDrawer.open'); if (dr && typeof toggleDrawer === 'function') toggleDrawer(true); } catch (_) {}
      try { if (typeof LOOK !== 'undefined' && LOOK.get() !== look) LOOK.set(look); } catch (_) {}
      if (kind === 'screen') {
        try { if (document.querySelector('#modalBg.open') && typeof closeModal === 'function') closeModal(true); } catch (_) {}
        try { if (typeof setScreen === 'function' && typeof screenNow === 'function' && screenNow() !== target) setScreen(target); } catch (_) {}
      } else if (kind === 'settings') {
        const curOpen = !!document.querySelector('#modalBg.open') && window.S && S.openModalId === 'settings' && S.settingsPage === target;
        if (!curOpen) {
          if (typeof openSettings === 'function') openSettings(target);
          else { if (window.S) S.settingsPage = target; if (typeof openModal === 'function') openModal('settings'); }
        }
      } else if (kind === 'modal') {
        const curOpen = !!document.querySelector('#modalBg.open') && window.S && S.openModalId === target;
        if (!curOpen && typeof openModal === 'function') openModal(target);
      }
    }""", [look, kind, target])
    await page.wait_for_timeout(15)


async def setup_offline_route(page):
    async def route(r):
        u = r.request.url
        if 'maplibre-gl.js' in u:
            await r.fulfill(body=MAP_STUB, content_type='text/javascript')
        elif u.startswith(('file:', 'data:', 'blob:')):
            await r.continue_()
        else:
            await r.abort()
    await page.route('**/*', route)


async def run_for_look(browser, look):
    ctx = await browser.new_context(viewport={'width': 1366, 'height': 768})
    page = await ctx.new_page()
    await setup_offline_route(page)
    await page.add_init_script(SAFE_DIALOG_STUB)
    page_errors = []
    page.on('pageerror', lambda e: page_errors.append(str(e)))
    page.on('console', lambda m: page_errors.append(f'console.error: {m.text}') if m.type == 'error' and 'Failed to load resource' not in m.text else None)

    await page.goto(APP, wait_until='domcontentloaded')
    await page.wait_for_function("() => typeof enterApp === 'function' && typeof LOOK !== 'undefined'", timeout=25000)
    await page.evaluate("""(look) => {
      LOOK.set(look);
      enterApp('new_gps');
      if (window.S && S.readings && S.readings.length > 8) { S.scanIdx = 8; }
    }""", look)
    await page.wait_for_timeout(300)

    results = {}
    excluded_log = []
    total_pressed = 0
    seen_settings_nav = set()
    seen_main_header = set()

    contexts = (
        [('screen', s, 'body') for s in MAIN_SCREENS]
        + [('settings', sp, '#modalBg.open .modal') for sp in SETTINGS_PAGES]
        + [('modal', m, '#modalBg.open .modal') for m in MODALS]
    )

    for kind, target, scope in contexts:
        ctx_id = f'{kind}:{target}'
        await reset_to_context(page, look, kind, target)
        btns = await collect_buttons(page, scope)
        print(f'  [{look}] {ctx_id}: {len(btns)} visible buttons', flush=True)
        ctx_res = {}
        for b in btns:
            reason = exclude_reason(b)
            if reason:
                excluded_log.append((ctx_id, b['key'], reason))
                continue
            # Avoid repeating identical shared Settings sidebar buttons across subpages
            if kind == 'settings' and b['onclick'].startswith('openSettings('):
                if b['key'] in seen_settings_nav:
                    continue
                seen_settings_nav.add(b['key'])
            # Avoid repeating identical shared top-header buttons across the 3 main screens
            if kind == 'screen' and target != 'map' and b['key'] in seen_main_header:
                continue
            if kind == 'screen' and target == 'map':
                seen_main_header.add(b['key'])
            await reset_to_context(page, look, kind, target)
            await collect_buttons(page, scope)
            err_before = len(page_errors)
            before_st = await snapshot_state(page)
            clicked = await page.evaluate("""(key) => {
              const el = [...document.querySelectorAll('button')].find(x => x.dataset.paKey === key);
              if (!el || el.disabled) return { ok: false };
              const wasOn = el.classList.contains('on') || el.classList.contains('active') || el.getAttribute('aria-pressed') === 'true';
              el.click();
              const isOn = el.classList.contains('on') || el.classList.contains('active') || el.getAttribute('aria-pressed') === 'true';
              return { ok: true, toggled: wasOn !== isOn };
            }""", b['key'])
            await page.wait_for_timeout(10)
            after_st = await snapshot_state(page)
            new_errs = page_errors[err_before:]
            if clicked.get('ok'):
                total_pressed += 1
            effect = {
                'modalId': after_st['modalId'] if after_st['modalOpen'] else '',
                'settingsPage': after_st['settingsPage'] if after_st['modalOpen'] and after_st['modalId'] == 'settings' else '',
                'screen': after_st['screen'],
                'drawerOpen': after_st['drawerOpen'],
                'searchOpen': after_st['searchOpen'],
                'toggled': bool(clicked.get('toggled')),
                'errors': new_errs,
                'beforeModal': before_st['modalId'],
            }
            ctx_res[b['key']] = effect
        results[ctx_id] = ctx_res

    await ctx.close()
    return results, excluded_log, page_errors, total_pressed


async def main():
    print('=== Item 13: press_all_2d_3d.py ===')
    print('Excluded button categories & reasons:')
    for code, _pat, reason in EXCLUDED_RULES:
        print(f'  - {code}: {reason}')

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        res3d, excl3d, errs3d, cnt3d = await run_for_look(browser, '3d')
        res2d, excl2d, errs2d, cnt2d = await run_for_look(browser, '2d')
        await browser.close()

    print(f'Pressed buttons: 3D={cnt3d} (excluded={len(excl3d)}), 2D={cnt2d} (excluded={len(excl2d)})')

    failures = []
    if errs3d:
        failures.append(f'3D page/console errors ({len(errs3d)}): {errs3d[:5]}')
    if errs2d:
        failures.append(f'2D page/console errors ({len(errs2d)}): {errs2d[:5]}')

    # Compare effects for buttons present in both 3D and 2D
    mismatches = []
    compared = 0
    for ctx_id in res3d:
        r3 = res3d.get(ctx_id, {})
        r2 = res2d.get(ctx_id, {})
        for key, e3 in r3.items():
            if key not in r2:
                continue
            compared += 1
            e2 = r2[key]
            # Normalize effect signature (exclude transient error list already checked)
            sig3 = (e3['modalId'], e3['settingsPage'], e3['screen'], e3['drawerOpen'], e3['searchOpen'])
            sig2 = (e2['modalId'], e2['settingsPage'], e2['screen'], e2['drawerOpen'], e2['searchOpen'])
            if sig3 != sig2:
                mismatches.append((ctx_id, key, sig3, sig2))

    print(f'Compared shared buttons across 3D vs 2D: {compared} | Mismatches: {len(mismatches)}')
    for ctx_id, key, s3, s2 in mismatches[:20]:
        print(f'  MISMATCH [{ctx_id}] {key}: 3D={s3} vs 2D={s2}')

    if mismatches:
        failures.append(f'{len(mismatches)} effect mismatch(es) between 3D and 2D')
    if cnt3d < 40 or cnt2d < 40:
        failures.append(f'Unexpectedly low button press count: 3D={cnt3d}, 2D={cnt2d}')

    if failures:
        for f in failures:
            print('FAIL:', f)
        sys.exit(1)

    print('PASS: All eligible buttons pressed with 0 errors and matching 3D/2D effects.')


if __name__ == '__main__':
    asyncio.run(main())
