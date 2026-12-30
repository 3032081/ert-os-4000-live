"""Offline Playwright regression for the mini-section point card."""
from pathlib import Path

from playwright.sync_api import sync_playwright

INDEX = Path(__file__).resolve().parents[1] / "index.html"

# Observe real frames, including timer-driven repaints, without forcing redraws
# while waiting for the card to appear or disappear.
PROBE = """c => {
    const ctx = c.getContext('2d');
    const probe = c.cardProbe = {frame:0, lines:[], box:false};
    for (const key of ['fillRect','strokeRect','fillText']) {
        const original = ctx[key];
        ctx[key] = function(...args) {
            const [a,b,w,h] = args;
            if (key === 'fillRect' && a === 0 && b === 0 &&
                Math.abs(w-SCR.rect(c).width)<2 && Math.abs(h-SCR.rect(c).height)<2) {
                probe.frame++;
                probe.lines = [];
                probe.box = false;
            }
            if (key === 'strokeRect' && h === 38) probe.box = true;
            if (key === 'fillText' && probe.box && probe.lines.length < 2)
                probe.lines.push(String(a));
            return original.apply(this,args);
        };
    }
}"""

INTERSECTION = """c => {
    drawMiniSection();
    const r = c.getBoundingClientRect(), size = SCR.rect(c);
    let point = c._calPt;
    if (S.miniMode === '2d') {
        const p = c._plot;
        point = {x:p.pl + (S.flipLR ? 1-S.calX : S.calX)*p.gw, y:p.pt + S.calZ*p.gh};
    }
    return [r.left + point.x*r.width/size.width, r.top + point.y*r.height/size.height];
}"""


def check(page, canvas, mode):
    page.evaluate("mode => setMiniMode(mode)", mode)
    if not page.evaluate("S.calOn"):
        page.click("#ms-cal")
    page.mouse.move(1, 1)
    page.wait_for_function("mode => S.miniMode === mode", arg=mode)
    x, y = canvas.evaluate(INTERSECTION)
    initial = canvas.evaluate("c => c.cardProbe")
    assert initial["frame"] and not initial["box"], (mode, initial)
    assert page.evaluate("([x,y])=>document.elementFromPoint(x,y)?.id==='miniSecCanvas'", [x, y])
    page.mouse.move(x, y)
    page.wait_for_function("""frame => {
        const p = document.querySelector('#miniSecCanvas').cardProbe;
        return p.frame > frame && p.box && p.lines.length === 2;
    }""", arg=initial["frame"], timeout=1500)
    visible = canvas.evaluate("c => c.cardProbe")
    value, position = visible["lines"]
    assert "Ω" in value and "X:" in position and "Z:" in position, visible
    page.mouse.move(1, 1)
    # Leave triggers a 400 ms timer. The slower 2200 ms idle timeout must
    # not mask a missing pointerleave handler.
    page.wait_for_function("""frame => {
        const c = document.querySelector('#miniSecCanvas'), p = c.cardProbe;
        return !c.matches(':hover') && p.frame > frame && !p.box && !p.lines.length;
    }""", arg=visible["frame"], timeout=1600)
    print("PASS", mode, value, position, "hidden after pointer leave")


def main():
    with sync_playwright() as pw:
        with pw.chromium.launch() as browser:
            page = browser.new_page(viewport={"width": 1600, "height": 1000}, offline=True)
            page.route("**/*", lambda r: r.continue_() if r.request.url.startswith("file:") else r.abort())
            page.set_default_timeout(15000)
            page.goto(INDEX.as_uri(), wait_until="domcontentloaded")
            page.wait_for_function("typeof enterApp === 'function' && typeof map !== 'undefined' && !!map")
            page.evaluate("enterApp('new_gps')")
            page.wait_for_function("_entered")
            page.evaluate("setMiniHeightPct(60)")
            canvas = page.locator("#miniSecCanvas")
            canvas.evaluate(PROBE)
            for mode in ("2d", "3d"):
                check(page, canvas, mode)


if __name__ == "__main__":
    main()
