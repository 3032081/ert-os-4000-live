"""Run with python waves/tests/curves_bar_rho.py after installing Playwright Chromium."""
from pathlib import Path

from playwright.sync_api import sync_playwright


def check(page):
    page.set_default_timeout(4000)
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    page.evaluate("""() => {
        document.querySelector('#splashScreen').style.setProperty('display','none','important');
        document.querySelector(".app").style.setProperty("--ui", "1");
        S.mapDisabled = true;
        S.grid.on = false;
        applyMapEnabledState();
        if (S.electrodes.length < 4)
            S.electrodes = Array.from({length:8}, (_,i)=>({id:i+1,rc:1}));
        S.readings = [10,40,100,500,2000,90].map((rho,k)=>({
            rho, i:100+k, v:20+k, z:k+1, a:1,b:4,m:2,n:3
        }));
        S.scanIdx = S.readings.length;
        S.scanning = false;
        // Capture the actual drawing operations in logical canvas coordinates.
        for (const id of ['fvRead','fvRhoCurve']) {
            const cv = document.getElementById(id), ctx = cv.getContext('2d');
            for (const method of ['fillRect','arc']) {
                const draw = ctx[method].bind(ctx);
                cv[method] = [];
                ctx[method] = (...args) => {
                    cv[method].push(args);
                    if (cv[method].length > 24) cv[method].shift();
                    return draw(...args);
                };
            }
        }
        drawFieldSide();
    }""")

    def box(selector):
        b = page.locator(selector).bounding_box()
        assert b and min(b["width"], b["height"]) > 0, (selector, b)
        return b

    def settle():
        page.evaluate("() => new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))")

    settle()
    inj, rho, read = map(box, ["#fvInj", "#fvRhoCurve", "#fvRead"])
    assert page.locator("#mapOff").evaluate("e=>getComputedStyle(e).direction") == "rtl"
    assert abs(box(".fv-i")["width"] - box(".fv-r")["width"]) <= 2
    assert inj["x"] > read["x"] and abs(inj["x"] - rho["x"]) < 2
    assert inj["y"] + inj["height"] <= rho["y"] + 1

    def bars():
        rects = page.eval_on_selector("#fvRead", "e=>e.fillRect.slice(-6)")
        w, h = page.eval_on_selector("#fvRead", "e=>[SCR.rect(e).width,SCR.rect(e).height]")
        assert len(rects) == 6 and all(abs(y+bh-rects[0][1]-rects[0][3])<1 and h-9<y+bh<h for x,y,bw,bh in rects)
        assert rects[0][0] < 39 and rects[-1][0]+rects[-1][2] < w and max(r[2] for r in rects)-min(r[2] for r in rects)<1
        assert max(b[3] for b in rects) > .83*h
        return rects

    before = bars()
    for k, value in [(1, 40), (4, 2000), (2, 100)]:
        point = page.eval_on_selector("#fvRhoCurve", "e=>e._pts")[k]
        page.eval_on_selector("#fvRhoCurve", "e=>e.arc.length=0")
        if k == 2:
            page.locator("#fvRhoCurve").click(position=dict(x=point["x"], y=point["y"]))
        else:
            x, y, w, h = before[k]
            page.locator("#fvRead").click(position=dict(x=x+w/2, y=y+h/2))
        settle()
        for name, expected in [("fvCnt", f"#{k+1}/6 ★"), ("fvI", f"{100+k} mA"),
                               ("fvV", f"{20+k} mV"), ("fvRho", f"{value} Ω·m")]:
            actual = page.locator("#"+name).inner_text()
            if name == "fvRho":
                assert actual.startswith(str(value)) and ("Ω·m" in actual or "أوم·م" in actual), (name, actual, expected)
            else:
                assert actual.startswith(expected), (name, actual, expected)
        assert page.eval_on_selector("#fvRhoCurve", """(e,p)=>e.arc.some(([x,y,r])=>
            r>4 && r<5 && Math.hypot(x-p.x,y-p.y)<1)""", point)
        assert page.eval_on_selector("#fvRead", """(e,x)=>e.arc.slice(-1).some(
            ([cx])=>Math.abs(cx-x)<1)""", before[k][0]+before[k][2]/2)

    def drag(selector, dx, dy):
        b = box(selector)
        x, y = b["x"]+b["width"]/2, b["y"]+b["height"]/2
        old = box("#fvRead")
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x+dx, y+dy, steps=8)
        page.mouse.up()
        settle()
        new = box("#fvRead")
        for key, delta in [("width", dx), ("height", -dy)]:
            assert abs(new[key]-old[key]-delta)<3, (selector, old, new)
        bars()

    drag("#fvRowSplit", 0, -48)
    drag("#fvColSplit", 72, 0)
    after = bars()
    assert after[4][3] > before[4][3]+40 and after[4][2] > before[4][2]+3
    drag("#fvColSplit", -72, 0)
    drag("#fvRowSplit", 0, 48)


if __name__ == "__main__":
    with sync_playwright() as pw:
        with pw.chromium.launch() as browser:
            check(browser.new_page(offline=True, viewport={"width": 1440, "height": 960}))
    print("PASS: 50/50 layout, linked readings, RTL dragging and bar scaling")
