# ERT OS 4000 — دليل العمل المشترك (Claude + Antigravity)

This repo is edited by the owner through two AI tools. `main` is the single source of truth and is published live by GitHub Pages: https://3032081.github.io/ert-os-4000-live/

## البدء / Start (every session, before anything else)
1. `git status` must be clean. If it is not, commit that work to a branch first; never discard it.
2. `git fetch --prune origin`, `git switch main`, `git pull --ff-only origin main`.
3. Read "الحالة الآن" and the top of "سجل التسليم" below, then `git branch -r`. An open `claude/*` or `antigravity/*` branch is unfinished work: read its last commit message and `git log -p main..<branch>`.
4. Tell the owner in one or two Arabic lines where the work stopped and what is next, then continue from there.

## أثناء العمل / While working
1. Work on your own branch: `claude/<topic>` or `antigravity/<topic>`. Never commit to the other tool's branch. Antigravity may also use `agy-work`; treat it as an `antigravity/*` branch.
2. Commit and push the branch after every finished step, so the other tool can continue if this one stops (quota, power). Branches are not published on the live site. An unfinished commit starts with `wip:` and says what is left.
3. To take over a stopped branch, start your own from it: `git switch -c claude/<topic> origin/antigravity/<topic>` (or the reverse).

## الإنهاء / Finish
1. `git fetch origin && git merge origin/main`, then check: the page boots to 100% with no console errors, on phone and desktop widths, in Arabic and in English.
2. Update "الحالة الآن" and add one line at the top of the handoff log: date, tool, what changed, what is next.
3. Show the owner the result. After the owner approves: `git switch main && git pull --ff-only origin main && git merge --no-ff <branch> && git push origin main`. This publishes the live site. Then delete your merged branch.

## إذا رُفض الرفع / If a push is refused (HTTP 403)
Commit locally, then make one file with `git fetch origin && git format-patch origin/main --stdout > handoff.patch` and give it to the owner. The other tool applies it on a new branch with `git am -3 handoff.patch`, tests it and pushes it. Never hand over a whole `index.html`: that can erase the other tool's work. Never put a token in the repo, the remote URL or the chat.

## العمل معًا في نفس الوقت / Working at the same time
- Each tool takes a different section of `index.html` (list below) and writes it in its branch name, for example `claude/report-pdf` and `antigravity/map-tools`.
- Do not reformat, reorder or move code outside your section: it is one file, and that is what causes conflicts.
- Whoever finishes second merges `origin/main` into their branch and tests again. In a conflict keep both changes; if they contradict each other, ask the owner.
- Never use `push --force`, `reset --hard`, or replace the whole `index.html` with an older copy or a generated one.

## الملفات / Files
- `index.html`: the whole app (UI, simulator, report, logo, sound). Edit it in place; do not regenerate or minify it.
- `vendor/`: map (MapLibre GL 4.7.1) and QR (qrcode-generator 2.0.4) libraries with their licences; do not edit them. A new version gets a new folder name, and its path changes in `index.html` and in `VENDOR_URLS` in `sw.js`.
- `sw.js`: offline cache. `manifest.webmanifest`, `icon.svg`: PWA files.
- Load order in `index.html`: splash HTML → `ErtLogo` and sky scene → map library → app → sound → `L10N`. Keep it, so the opening scene shows while files download.
- In `index.html`: `ErtLogo` = Earth/Moon/Sun logo, `SND` = sound engine, `buildAiReportHtml` = report (12 pages, up to 14 for 128 electrodes), `rebuildSurvey` / `evalSubsurface` = synthetic data, `S.grid` + `grid*` = square 3D survey, `saveLastSession` / `stashUnsaved` = autosave.
- Sections are marked `// ================= NAME =================` in `index.html`. Safe split for working together: map and GPS / square survey / 2D and 3D sections / files and settings / report and PDF / sound / opening page and logo / `L10N`. `L10N` holds the `EN` table that both need: add lines, never re-sort.
- Any copy kept elsewhere (such as `ert_os_google_maps_live.html`) is updated from this repo, never the other way round.

## قواعد ثابتة / Fixed rules
- All readings are simulated. Keep the "محاكاة — ليست نتائج ميدانية" notice on every report page until real, verified instrument data is connected.
- No control code for the 1200V circuit before review by a qualified electrical safety engineer.
- `FAULT_LATCHED` never clears automatically.
- Never mix languages in one screen, drawing or report. Write new text in Arabic and add its English line to the `EN` table inside `L10N`. Logos, company and product names stay in English.
- This repo is public: never commit passwords, API keys or client data.

## رغبات صاحب المشروع / Owner's wishes
- Improve the project as it is; no rebuild. Show visual changes before publishing and always provide the live preview page.
- Square survey: the user marks the square, scans line by line, saves each line before the next, then saves all. Work must survive the device being closed.
- Default 16 electrodes. Keep the approved opening page (real sky, E4 on the Sun, gold 3D name, Windows badge under the name, silver 3D tagline that does not move, faint star glints behind the card). The words are: gold, quartz, voids, groundwater, mining; no archaeology or treasure on the opening page.

## الحالة الآن / Current state
- Live: `main`, with `antigravity/map-tools` + `claude/opening-tune` merged (opening page + top language bar + synced search mode buttons). The owner confirmed on a real phone (2026-12-25): Google map shows and moves, own position shows, sound plays, and the app opens and works in flight mode.
- Claude: `claude/opening-tune` merged into `main`.
- Antigravity: `antigravity/map-tools` updated splash top bar (Language + Sound on start/right, `NORTH NAVIGER P` centered as OEM badge, `ERT OS 4000 • TerraMind AI` on end/left) and moved `#selLangWrap` out of `#hdrExtra` (`المهام`) to the far-end corner of `.hdr-acts` in the main header; awaiting owner review before merging to `main`.
- `origin/claude/report-pdf`, `origin/claude/report-followup`, `origin/claude/offline-libs` and `origin/claude/opening-tune` are fully merged.
- Next: verify splash top bar and main header language picker in preview; merge to `main` after owner approval.

## سجل التسليم / Handoff log
- 2026-12-25 — Antigravity — fixed `SND.royalBoot()` autoplay/click `ctx.resume().then(...)` execution and added a dedicated Sound Settings section inside `openModal('settings')` (volume, mute, `bootTone`: space/royal/crystal/off, `clickTone`: soft/crystal/tech/classic, and UI/inj/alert toggles) while preserving all existing `🔊` buttons (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — locked `.splash-card` `minHeight` in `finish()` before hiding `#bootPanel`/`#subCv` (with `margin:auto 0` on `#splashActions`) so the card keeps its exact size after loading, and merged to `main` (`antigravity/map-tools`).
- 2026-12-25 — Antigravity — moved `#btnCloseApp` (`✕`) to the top-right corner of `#topHdr` (start of `.hdr-right`, matching `#btnCloseSplash` on splash) on `antigravity/map-tools`. Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — redesigned `#btnExpandHdr` (`.taskbar-edge-btn`: `24px` slim × `>=185px` wide flush top tab) and `#drawerEdgeBtn` (`.drawer-edge-btn`: `26px` slim × `148px` tall vertical edge grip with `writing-mode:vertical-rl`) like professional desktop software (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — softened `SND.royalBoot()` into an ultra-calm deep-space ambient soundscape (3.2s cosmic `ConvolverNode` reverb, gentle pink-noise cosmic murmur/breeze, soft pure-sine Eb-Maj9 pad, and slow-blooming starlight whisper notes) (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — upgraded `SND.royalBoot()` to a studio-grade polyphonic Eb-Major-9th synthesizer with cached stereo hall `ConvolverNode` reverb, warm detuned sawtooth/lowpass pad, `Eb2` sub-bass anchor, and 3-partial crystal bell motif (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — enlarged `#splashScreen .win3d-badge` (`zoom:.96`), sharpened `drawGold3D` letter edges (`#421802` outer contour + bright ivory-gold inner rim) for `NORTH NAVIGER P` and `ERT PRO AI 4000`, and hid `#subCv` after loading completes (`finish()`) so `#splashActions` appears neatly stacked (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — added signature `SND.royalBoot()` D-Major-9th fanfare with warm sub-pad & crystal harmonic halo, triggered automatically when boot loading finishes at 100% (`finish()` in `showSplash()`) with autoplay-unlock fallback (`pendingBoot`), plus on `enterApp`/`unlockDevice`/`#sndTest` (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — replaced `.sp-oem-logo` with `#oemCv` canvas rendered & animated by the exact same `drawGold3D` solid-gold 3D slice/bevel/yaw/sheen engine as `#titleCv` (`ERT PRO AI 4000`), and matched `.brand-oem` in `#topHdr` to the same gold 3D color (`antigravity/map-tools`). Next: verify in preview then merge to `main`.
- 2026-12-25 — Antigravity — enlarged `NORTH NAVIGER P` (`.sp-oem-logo` to `clamp(22px,4vw,30px)` with perspective tilt & 6-layer 3D Earth-colored extrusion; `.brand-oem` to `12.5px` with 4-layer 3D extrusion) on `antigravity/map-tools`. Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — moved `#btnCloseSplash` (`✕`) to the top-right corner (`top:14px;right:14px`) outside `.splash-card` and enlarged it slightly (`44×44`, `18px`) on `antigravity/map-tools`. Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — moved `#splashScreen .win3d-badge` to the bottom-right corner (`bottom:14px;right:14px`) outside `.splash-card` while `#btnCloseSplash` (`✕`) stays at the top-left corner (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — moved `#btnCloseSplash` (`✕`) outside `.splash-card` to the fixed top-left corner (`top:12px;left:12px`) with `.win3d-badge` beside it (`left:56px`) on `antigravity/map-tools`. Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — moved `#splashScreen .win3d-badge` to top-left (`left:10px;right:auto`) on `>=1200px` and added `#btnCloseSplash` (`✕` calling `closeEntireApp()`) at top-left of `.splash-card` beside Sound (`🔊`); `#btnCloseApp` (`✕`) remains at the far-left of `#topHdr` (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — styled `NORTH NAVIGER P` (`.sp-oem-logo` and `.brand-oem`) in 3D Earth colors (cloud white `#ffffff`, sky/ocean blue `#7dd3fc`/`#0ea5e9`, continent green `#34d399`/`#10b981`) with multi-layer 3D extrusion (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — moved splash Sound button (`🔊`) to the top-left corner of `.splash-card` via `justify-content:space-between` on `.sp-card-top` (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — on `#splashScreen`, enlarged `NORTH NAVIGER P` (`.sp-oem-logo` to `clamp(18px,3.2vw,22px)` with 3D sun-gold gradient) as part of the E4 Sun/Earth emblem and moved the `ERT OS 4000 • TerraMind AI` pill to the bottom-right corner of `.splash-card` (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — styled `.drawer-edge-btn` (`#drawerEdgeBtn`) and `.taskbar-edge-btn` (`#btnExpandHdr`) to match the bottom `.btn-smart` buttons (`min-height:42px;padding:6px 18px;font-size:14.5px;border-radius:10px`, horizontal pill) on `antigravity/map-tools`. Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — added synced GPS, Offline Map cache, External USB/COM GPS, Manual Coordinates, Electrode Log, and AI Report quick controls into `#lineToolsBody` (with `max-height:55vh;overflow-y:auto`) above `#btnLineToolsToggle` (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — moved `#lineToolsBody` above the action row in `#fieldActionBar` so `#btnLineToolsToggle` (`▲ التحكم`) stays fixed in place and its menu opens above it (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — on `#splashScreen`, removed the `.sp-oem-badge` pill box, placed `NORTH NAVIGER P` (`.sp-oem-logo`) in sun-gold 3D lettering directly above `#splashLogoCv` as part of the E4 Sun/Earth emblem, and moved the `ERT OS 4000 • TerraMind AI` pill directly under `#spLangWrap` (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — reordered `#topHdr` end buttons to `⏻ Windows` → Sound (`🔊`) right before `#selLangWrap` → `#btnCloseApp` (`✕`) at the far-left edge on `antigravity/map-tools`. Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — removed `#hdrSubTxt` from `#topHdr`, placed `NORTH NAVIGER P` in sun-gold 3D lettering directly above `#hdrLogoCv` inside `.hdr-earth-wrap`, and kept `.hdr-acts` on the same row beside the logo on desktop (`>=1180px`) on `antigravity/map-tools`. Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — enlarged `#hdrLogoCv` (`106×62`, `r=24`) and `.brand-txt b` (`21px`) in `#topHdr`, and added `NORTH NAVIGER P` (`.brand-oem`) directly under `ERT PRO AI 4000` (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — translated `#btnTaskbarBelow` (`المهام`) via `L10N.txt` in `toggleBottomTaskbar` & `setLanguage`, and bumped `APP_CACHE` to `ert-os-4000-app-v2` in `sw.js` so browsers drop stale cached `index.html` immediately (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — removed mobile `@media(max-width:700px)` hardcoded `left:0!important;right:auto!important` on `.drawer-edge-btn` and `right:8px` on `.g-ctrls`, replacing them with logical `inset-inline-end` / `border-inline-*` so the Control drawer & button never jump sides on phones across languages (`antigravity/map-tools`). Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — moved `#selLangWrap` out of `#hdrExtra` (`المهام`) to the far-end corner of `.hdr-acts` in `#topHdr` (with inward-aligned `.lang-menu`) on `antigravity/map-tools`. Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — rearranged `.sp-card-top` on the splash screen into a 3-column centered layout: Language + Sound (`🔊`) together on start, `NORTH NAVIGER P` centered with `.sp-oem-badge` styling as the executing company, and `ERT OS 4000 • TerraMind AI` on end/left on `antigravity/map-tools`. Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — fixed RTL/LTR panel/drawer/control alignment (`inset-inline-start`/`inset-inline-end`, `html[dir="ltr"] .drawer.closed{transform:translateX(-105%)}`, direction-aware `syncDrawerEdgeBtn()` called in `setLanguage()`) and upgraded Square/Line buttons (`#btnGridMode`, `#btnGridModeSide`, `gridModal`) with crisp SVG icons (`SVG_SQ_ICON`, `SVG_LINE_ICON`), `syncGridModeBtn()`, and `L10N.EN` translations (`مربعات`/`خط`) on `antigravity/map-tools`. Next: owner review before merging to `main`.
- 2026-12-25 — Antigravity — merged `antigravity/map-tools` (`d120374`) into `main`: placed `win3d-badge` outside top-right (`@media(min-width:1200px)` fixed with `20px` clearance), placed `#spLangWrap` inside the top-right corner of `.splash-card`, and made `.splash-card` taller downwards (`padding-bottom:28px; gap:11px`).
- 2026-12-25 — Antigravity — final splash polish merged into `main`: moved `win3d-badge` outside below `.splash-card` (`z-index: 5`), gave `.sp-pill.active` and `[data-sp-mode].btn.on` a pressed-down look (`translateY` + inset shadow + gold glow), and placed enlarged `NORTH NAVIGER P` (`14px`) on the far left of the top row beside the sound button.
- 2026-12-25 — Antigravity — merged `origin/claude/opening-tune` into `antigravity/map-tools` and unified the best of both: kept Claude's `cardStars`, still 3D tagline (no archaeology/treasure), `⛏️ التعدين`, larger Windows badge, and safe `_spPreset` (applied on `new_gps` only from splash), combined with Antigravity's `.sp-top-lang` above `.splash-card`, clearer top badges, removal of `#spPresetNote`, and synced inside-app mode buttons (`🥇 ذهب وكوارتز`, `🕳️ فراغات وكهوف`, `🌊 مياه جوفية`, `⛏️ التعدين`). Next: owner review before merging to `main`.
- 2026-12-25 — Claude — opening page: tagline stands still and no longer mentions treasure, mining replaces archaeological research, larger Windows badge, card slightly clearer with star glints (`cardStars`); joined with Antigravity's language bar on top and speciality buttons. Specialities are now remembered in `_spPreset` and applied only by «مسح جديد» (`SP_PRESETS`), which fixes the `L10N.txt` error, the array being reset to full matrix, and a touch replacing the session waiting to be resumed. Next: owner approval.
- 2026-12-25 — Claude — map and QR libraries stored in `vendor/` and cached on first open; "offline copy" download is now one complete file (`standaloneHtml`); Cairo font can be cached. Tested with the server switched off. Next: owner approval.
- 2026-12-25 — Claude — live report and QR code checked after the merge; `alt` texts now translated by `L10N`. Next: owner's phone test of map and sound.
- 2026-12-25 — Claude — report redesigned on white paper: one stylesheet (`#repCss`) for preview, PDF and HTML file; figures drawn by `repFig` helpers from the simulated readings; fuller pages, contents list, depth table. Next: owner approval, then QR check on a real phone.
- 2026-12-25 — Claude — shared workflow (branches per tool, current state, owner's wishes), `CLAUDE.md`; hidden logo label is E4 in Arabic too. Next: see "الحالة الآن".
- 2026-12-25 — Claude — app now runs without WebGL or the map library (`makeMap` / `mapStandIn`, `MAP_OFF`; square is entered by numbers); phone toolbars are single sliding rows so map and section stay large; loading page and Windows badge in the opening design. Next: check on the real map and a real phone; tagline colour; PDF colours.
- 2026-12-24 — Claude — square survey reworked: pick 3 points on the map, scan and save line by line, then save the whole square; X/Y/Z point picking with linked sections; louder sound with touch unlock; opening page over the real night sky (5044 catalogue stars, d3-celestial data, BSD: keep the notice in `index.html`); one language at a time (`L10N`, Arabic and English complete). Next: full phrase tables for the other 20 languages; PDF colours; run without WebGL.
- 2026-12-24 — Claude — square survey (`S.grid`: parallel lines merged into one 3D volume, `gridVolume` / `drawGrid3D`), continuous autosave with a second copy and automatic files before work is replaced, heliocentric E4 logo. Next: check on the real map; run without WebGL; PDF colours.
- 2026-12-24 — Claude — electrode count 4/8/16/24/32/48/64/96/128, default 16 at 8 m spacing; report registry grows to as many pages as needed; real electrode distances in the report. Next: run without WebGL; PDF colours.
- 2026-12-24 — Claude — living Earth/Moon/Sun E4 logo, sound engine with mute and volume, simulation notice on the report, 12-page PDF print fix (`9689e1f`). Next: PDF colours and empty space; try sounds and map on the real device.
