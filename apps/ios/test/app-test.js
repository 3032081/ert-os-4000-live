// Runs inside the app in the simulator (see native/ErtViewController.swift). `step` and `lang` come from the driver.
const wait = ms => new Promise(r => setTimeout(r, ms));
const until = async (f, ms, what) => { const t = Date.now(); while (!f()) { if (Date.now() - t > ms) throw new Error('timeout: ' + what); await wait(250); } };
const need = (ok, what) => { if (!ok) throw new Error(what); };
const seen = () => ({ n: S.readings.length, i: S.scanIdx, count: S.count, dir: document.documentElement.dir, lang: document.documentElement.lang });
const out = { step, lang };
try {
  await until(() => getComputedStyle(document.getElementById('splashActions')).display !== 'none', 240000, 'opening page does not reach 100%');
  out.openedAfter = Math.round(performance.now() / 1000);
  if (step === 'open') {
    await wait(500); if (document.getElementById('lookAsk')) LOOK.pick('3d'); // the question of the first start
    if (lang !== 'ar') setLanguage(lang);
    await wait(1500);
    const edge = document.createElement('div'); edge.style.cssText = 'position:fixed;visibility:hidden;top:0;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)'; document.body.append(edge);
    const e = getComputedStyle(edge), safe = [e.paddingTop, e.paddingRight, e.paddingBottom, e.paddingLeft].join(' '); edge.remove();
    out.page = { url: location.origin, inner: innerWidth + 'x' + innerHeight, screen: screen.width + 'x' + screen.height, safe, secure: isSecureContext, webgl: !!document.createElement('canvas').getContext('webgl'), ios: (navigator.userAgent.match(/OS ([\d_]+)/) || [])[1] };
    need(innerHeight <= screen.height - 20, 'the page stands under the clock: ' + out.page.inner + ' of ' + out.page.screen);
    out.has = { share: !!navigator.share, print: typeof window.print, geolocation: !!navigator.geolocation, serial: !!navigator.serial, bluetooth: !!navigator.bluetooth, serviceWorker: !!navigator.serviceWorker, speech: !!(window.SpeechRecognition || window.webkitSpeechRecognition) };
    out.node = typeof require; out.look = LOOK.get();
  }
  if (step === 'scan') {
    enterApp('new_gps'); await wait(2500);
    S.scanIdx = 7; S.unsaved = true; saveLastSession(); await wait(500);
    out.state = seen(); need(out.state.n > 7, 'no readings');
  }
  if (step === 'resume') {
    enterApp('resume'); await wait(2500); out.state = seen();
    openModal('ai_report'); await wait(2500);
    const pages = [...document.querySelectorAll('#modalBg .rep-page')]; out.report = pages.length;
    need(pages.length > 9 && pages.every(p => p.querySelector('.rep-sim')?.textContent.trim()), 'a report page is without the simulation notice, pages: ' + pages.length); closeModal(true); await wait(500);
    out.owner = (openModal('about'), await wait(800), !!document.getElementById('ownerCard')); need(out.owner, 'the card of the owner is missing'); closeModal(true); await wait(800);
  }
  if (step !== 'open') need(out.state.dir === (lang === 'ar' ? 'rtl' : 'ltr') && out.state.lang.startsWith(lang), 'language did not stay: ' + JSON.stringify(out.state));
} catch (e) { out.fail = e.message; }
out.errors = window.__ertErrors; out.net = window.__ertNet;
return JSON.stringify(out);
