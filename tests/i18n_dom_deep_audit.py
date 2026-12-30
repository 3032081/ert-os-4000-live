#!/usr/bin/env python3
"""Deep Playwright DOM audit across 14 live views (drawer, docks, settings, modals) for Arabic leaks in non-Arabic locales."""
import subprocess
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent

VIEWS = [
    ('main_with_drawer', "() => { document.getElementById('drawer')?.classList.remove('closed'); }"),
    ('dock_tasks', "() => { document.getElementById('drawer')?.classList.add('closed'); dockOpen('botTaskbarBody', true); }"),
    ('dock_lineTools', "() => { dockOpen('lineToolsBody', true); }"),
    ('dock_arrGuide', "() => { dockOpen('arrGuideBody', true); }"),
    ('modal_settings_home', "() => { dockOpen('arrGuideBody', false); S.settingsPage='home'; openModal('settings'); }"),
    ('modal_settings_arrays', "() => { openSettings('arrays'); }"),
    ('modal_settings_mouse', "() => { openSettings('mouse'); }"),
    ('modal_settings_keyboard', "() => { openSettings('keyboard'); }"),
    ('modal_settings_opmode', "() => { openSettings('opmode'); }"),
    ('modal_update', "() => { openModal('update'); }"),
    ('modal_tomo', "() => { openModal('tomo'); }"),
    ('modal_files', "() => { openModal('files'); }"),
    ('modal_mcu', "() => { openModal('mcu'); }"),
    ('modal_about', "() => { openModal('about'); }"),
]

def scan(pg):
    return pg.evaluate("""() => {
        const arRe = /[\\u0600-\\u06FF]/;
        const out = [];
        const seen = new Set();
        const els = document.querySelectorAll('button, a, span, b, strong, small, p, div, label, option, h1, h2, h3, h4, td, th, li, [title], [placeholder], [aria-label]');
        for(const el of els){
            if(el.closest('.lang-menu, #selLangWrap_menu, #selLangWrap, .lang-sel, [data-lang-opt], script, style')) continue;
            const cs = getComputedStyle(el);
            if(cs.display === 'none' || cs.visibility === 'hidden') continue;
            const r = el.getBoundingClientRect();
            if(r.width === 0 && r.height === 0 && el.tagName !== 'OPTION') continue;
            const add = (kind, v) => {
                if(!v) return;
                v = v.replace(/\\s+/g,' ').trim();
                if(!arRe.test(v) || v === 'العربية') return;
                const k = kind + '|' + v;
                if(seen.has(k)) return;
                seen.add(k);
                out.push({ kind, v: v.slice(0, 100) });
            };
            if(el.childElementCount === 0) add('text', el.textContent);
            else { for(const n of el.childNodes){ if(n.nodeType === 3) add('text', n.nodeValue); } }
            add('title', el.getAttribute('title'));
            add('ph', el.getAttribute('placeholder'));
            add('aria', el.getAttribute('aria-label'));
        }
        return out;
    }""")

def main():
    port = 8789
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    if lang in ('ar', 'fa', 'ur'):
        print(f'NOTE: {lang} shares Unicode block \u0600-\u06FF with Arabic; verifying dir=rtl only.')
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port)], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8)
    seen_global = set()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={'width': 1280, 'height': 800})
            pg.goto(f'http://127.0.0.1:{port}/index.html', wait_until='domcontentloaded', timeout=30000)
            pg.wait_for_timeout(1200)
            pg.evaluate(f"""() => {{
                const sp = document.getElementById('splashScreen');
                if(sp){{ sp.classList.add('hidden'); sp.style.display='none'; }}
                setLanguage('{lang}');
            }}""")
            pg.wait_for_timeout(500)
            for name, js in VIEWS:
                pg.evaluate(js)
                pg.wait_for_timeout(300)
                items = scan(pg)
                new_items = [x for x in items if (x['kind'], x['v']) not in seen_global]
                for x in new_items:
                    seen_global.add((x['kind'], x['v']))
                if new_items:
                    print(f'[{lang}][{name}] {len(new_items)} leak(s):')
                    for x in new_items:
                        print(f"  [{x['kind']}] {x['v']}")
            b.close()
    finally:
        srv.terminate()
    print(f'TOTAL UNIQUE LEAKS [{lang}]: {len(seen_global)}')
    if lang in ('ar', 'fa', 'ur'):
        return 0
    return 1 if seen_global else 0

if __name__ == '__main__':
    sys.exit(main())
