"""Profile the simulated 128-electrode, 33-line case with Playwright Chromium."""
from collections import Counter
from pathlib import Path

from playwright.sync_api import sync_playwright


def profile():
    root = Path(__file__).resolve().parents[1]
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.route("http**://**/*", lambda route: route.abort())
        page.goto((root / "index.html").as_uri(), timeout=110000, wait_until="domcontentloaded")
        page.wait_for_function(
            "getComputedStyle(document.getElementById('splashActions')).display!='none'",
            timeout=90000,
        )
        page.evaluate("applySplashPreset('void'); enterApp('new_gps'); HELP.set({on:false})")
        page.evaluate("""selCount.value='128'; selArray.value='wenner';
            rebuildSurvey(false); gridApply('on',true); gridApply('n',33); closeModal(true)""")
        session = page.context.new_cdp_session(page)
        session.send("Profiler.enable")
        session.send("Profiler.setSamplingInterval", {"interval": 500})
        session.send("Profiler.start")
        state = page.evaluate("""() => {
            for (let i=0; i<33; i++) {
                if (S.grid.cur!==i) gridGoto(i);
                S.electrodes.forEach(e => e.checked=true);
                S.readings.forEach(d => d.rho*=1+i/100);
                S.scanIdx=S.readings.length;
                gridSaveLine();
            }
            gridRedraw();
            const volume=gridVolume();
            return [S.count,gridDone(),S.arr,S.readings.length,!!volume];
        }""")
        data = session.send("Profiler.stop")["profile"]
        print(browser.version, state)
        browser.close()
    assert state[:3] == [128, 33, "wenner"] and state[3] > 0 and state[4]
    hits = Counter()
    for node in data["nodes"]:
        frame = node["callFrame"]
        if "index.html" in frame["url"] and frame["functionName"]:
            hits[frame["functionName"], frame["lineNumber"] + 1] += node["hitCount"]
    total = len(data["samples"])
    print(total, "samples", (data["endTime"] - data["startTime"]) / 1000, "ms elapsed")
    for (name, line), count in hits.most_common(10):
        print(name, line, count, f"{100 * count / total:.2f}%")


if __name__ == "__main__":
    profile()
