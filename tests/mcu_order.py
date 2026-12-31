# Readings of a device: only what was measured counts as measured, and it is still there after closing and opening
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
SEND = """from => { const q = window._q = window._q || [...S.readings].reverse().map(r => [r.a,r.b,r.m,r.n]); // the device measures in another order than the program
  q.slice(...from).forEach((e, i) => MCU_HUB.ingestBenchLine(['DATA',S.arr,i+1,...e,12.5,30,40,(500 + from[0] + i),'BENCH_SIM'].join(','))); }"""
STATE = "() => ({ idx:S.scanIdx, n:S.readings.length, src:S.readings.map(r => r.src ? 1 : 0).join(''), rho:S.readings.slice(0, 7).map(r => r.rho) })"
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport=dict(width=1366, height=768)); errs = []
    c.route('http**://**/*', lambda r: r.abort())
    def go(how):
        p = c.new_page(); p.on('pageerror', lambda e: errs.append(str(e)))
        p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
        p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
        p.evaluate(f"enterApp('{how}')"); p.wait_for_function('_entered'); p.wait_for_timeout(800); return p
    p = go('new_gps'); p.evaluate("setOpMode('operational')")
    p.evaluate(SEND, [0, 5]); s = p.evaluate(STATE)
    ok('after 5 readings: 5 count, and they are the 5 of the device', s['idx'] == 5 and s['src'] == '1' * 5 + '0' * (s['n'] - 5) and s['rho'][:5] == [500, 501, 502, 503, 504], s)
    p.evaluate(SEND, [2, 4]); s = p.evaluate(STATE)
    ok('a repeated reading is not counted twice', s['idx'] == 5, s['idx'])
    p.evaluate("saveLastSession()"); p.close(); p = go('resume'); s = p.evaluate(STATE)
    ok('after closing: the same 5 readings', s['idx'] == 5 and s['src'].rstrip('0') == '1' * 5 and s['rho'][:2] == [500, 501], s)
    p.evaluate("() => { const have = new Set(S.readings.slice(0, 5).map(quadKey)); window._q = S.readings.filter(r => !have.has(quadKey(r))).map(r => [r.a,r.b,r.m,r.n]); }")
    p.evaluate(SEND, [0, 1]); s = p.evaluate(STATE); ok('the survey goes on from 5', s['idx'] == 6, s['idx'])
    p.evaluate(SEND, [1, 9999]); s = p.evaluate(STATE)
    ok('at the end every reading is from the device', s['idx'] == s['n'] and '0' not in s['src'], s)
    p.evaluate("saveLastSession()"); p.close(); p = go('resume'); s = p.evaluate(STATE)
    ok('a finished survey is whole after closing', s['idx'] == s['n'] and '0' not in s['src'], s)
    p.evaluate("() => { resetSurveyScan(); }"); p.evaluate(SEND.replace('reverse()', 'slice()'), [0, 1]); s = p.evaluate(STATE)
    ok('after a restart the count begins again', s['idx'] == 1, s['idx'])
    ok('no page errors', not errs, errs[:2]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
