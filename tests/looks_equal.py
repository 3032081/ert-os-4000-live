# The 2D and the 3D look of the program have the same buttons, working or not in the same way; only the picture differs. And no button of the bars stands on another (owner, 2027-01-02, 12:53)
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
G = """() => { const o = {}; document.querySelectorAll('button,input,select,a[href],[onclick]').forEach(e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); if(r.width < 3 || r.height < 3 || c.visibility === 'hidden' || +c.opacity < .05) return; o[(e.id || '') + '|' + (e.getAttribute('onclick') || e.name || e.type || '').slice(0, 60)] = !!e.disabled; }); return o; }"""
ON = """() => { const o = []; for(const s of ['#fieldActionBar .fab-row', '.ms-row', '.hdr-row1', '#mapQuickBar']) document.querySelectorAll(s).forEach(e => { const L = [...e.querySelectorAll('.btn')].filter(b => b.offsetWidth && getComputedStyle(b).visibility !== 'hidden').map(b => [b.getBoundingClientRect(), b.id || b.textContent.trim().slice(0, 18)]).sort((p, q) => p[0].left - q[0].left); [...e.querySelectorAll('.btn')].forEach(b => { if(b.offsetWidth && b.scrollWidth - b.clientWidth > 3 && !b.classList.contains('b3')) o.push([b.id || b.textContent.trim().slice(0, 18), 'cut', b.scrollWidth - b.clientWidth]); }); L.forEach(([r, n], i) => { if(i && L[i - 1][0].bottom > r.top + 4 && r.bottom > L[i - 1][0].top + 4 && L[i - 1][0].right - r.left > 2) o.push([L[i - 1][1], n, Math.round(L[i - 1][0].right - r.left)]); }); }); return o; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--enable-webgl', '--ignore-gpu-blocklist', '--use-gl=swiftshader'])
    for w, h in ((1280, 720), (1366, 768)):
        R = {}
        for look in ('2d', '3d'):
            p = b.new_page(viewport=dict(width=w, height=h)); p.route('http**://**/*', lambda r: r.abort()); p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri()); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
            p.evaluate(f"LOOK.set('{look}'); enterApp('new_gps')"); p.wait_for_function('_entered'); p.evaluate("HELP.set({on:false}); selArray.value = 'dipole'; S.grid.on = true; S.grid.n = 3; rebuildSurvey(true); for(let i = 0; i < 3; i++){ gridGoto(i); S.scanIdx = S.readings.length; gridSaveLine(); }"); p.wait_for_timeout(900)
            steps = [("screen " + s, f"setScreen('{s}')") for s in ('map', 'black', 'ground')] + [('view ' + m, f"setMiniMode('{m}')") for m in ('2d', '3d', 'xr')] + [('settings ' + q, f"openSettings('{q}')") for q in ('home', 'ctl', 'tasks', 'ground', 'topo')] + [('window ' + q, f"closeModal(true); openModal('{q}')") for q in ('grid', 'files', 'tomo', 'mcu', 'workTypes')]
            for name, js in steps:
                p.evaluate(js); p.wait_for_timeout(500); R.setdefault(name, []).append(p.evaluate(G)); o = p.evaluate(ON) if name.startswith(('screen', 'view')) else []
                if o: bad.append((w, look, name, o))
            p.close()
        for name, (x, y) in R.items():
            if x != y: bad.append((w, name, sorted(set(x) ^ set(y))[:5] or [k for k in x if x[k] != y[k]][:5]))
        print(w, {k: len(v[0]) for k, v in R.items()})
    b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
