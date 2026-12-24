# ERT OS 4000 — دليل العمل المشترك (Claude + Antigravity)

This repo is edited by the owner through two AI tools. `main` is the single source of truth and is published live by GitHub Pages: https://3032081.github.io/ert-os-4000-live/

## قبل أي تعديل / Before editing
1. `git pull --ff-only origin main` — always start from the latest version.
2. Read the "سجل التسليم" section at the end of this file.
3. Only one tool works at a time. Never force-push. If the push is rejected, pull, re-apply your change, test again.

## بعد كل تعديل / After editing
1. Check that the page boots to 100% with no console errors, on phone and desktop widths.
2. Add one line at the top of the handoff log: date, tool, what changed, what is next.
3. Commit with a clear message, then push to `main` when the owner approves publishing.

## الملفات / Files
- `index.html`: the whole app (UI, simulator, report, logo, sound). Edit it in place; do not regenerate or minify it.
- `sw.js`: offline cache. `manifest.webmanifest`, `icon.svg`: PWA files.
- Load order in `index.html`: splash HTML → `ErtLogo` and sky scene → map library → app → sound → `L10N`. Keep it, so the opening scene shows while files download.
- In `index.html`: `ErtLogo` = Earth/Moon/Sun logo, `SND` = sound engine, `buildAiReportHtml` = report (12 pages, up to 14 for 128 electrodes), `rebuildSurvey` / `evalSubsurface` = synthetic data, `S.grid` + `grid*` = square 3D survey, `saveLastSession` / `stashUnsaved` = autosave.
- Any copy kept elsewhere (such as `ert_os_google_maps_live.html`) is updated from this repo, never the other way round.

## قواعد ثابتة / Fixed rules
- All readings are simulated. Keep the "محاكاة — ليست نتائج ميدانية" notice on every report page until real, verified instrument data is connected.
- No control code for the 1200V circuit before review by a qualified electrical safety engineer.
- `FAULT_LATCHED` never clears automatically.
- Never mix languages in one screen, drawing or report. Write new text in Arabic and add its English line to the `EN` table inside `L10N`. Logos, company and product names stay in English.
- This repo is public: never commit passwords, API keys or client data.

## سجل التسليم / Handoff log
- 2026-12-25 — Claude — app now runs without WebGL or the map library (`makeMap` / `mapStandIn`, `MAP_OFF`; square is entered by numbers); phone toolbars are single sliding rows so map and section stay large; loading page and Windows badge in the opening design. Next: check on the real map and a real phone; tagline colour; PDF colours.
- 2026-12-24 — Claude — square survey reworked: pick 3 points on the map, scan and save line by line, then save the whole square; X/Y/Z point picking with linked sections; louder sound with touch unlock; opening page over the real night sky (5044 catalogue stars, d3-celestial data, BSD: keep the notice in `index.html`); one language at a time (`L10N`, Arabic and English complete). Next: full phrase tables for the other 20 languages; PDF colours; run without WebGL.
- 2026-12-24 — Claude — square survey (`S.grid`: parallel lines merged into one 3D volume, `gridVolume` / `drawGrid3D`), continuous autosave with a second copy and automatic files before work is replaced, heliocentric E4 logo. Next: check on the real map; run without WebGL; PDF colours.
- 2026-12-24 — Claude — electrode count 4/8/16/24/32/48/64/96/128, default 16 at 8 m spacing; report registry grows to as many pages as needed; real electrode distances in the report. Next: run without WebGL; PDF colours.
- 2026-12-24 — Claude — living Earth/Moon/Sun E4 logo, sound engine with mute and volume, simulation notice on the report, 12-page PDF print fix (`9689e1f`). Next: PDF colours and empty space; try sounds and map on the real device.
