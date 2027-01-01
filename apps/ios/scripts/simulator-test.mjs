// Starts the built app in simulators: node scripts/simulator-test.mjs <App.app> <folder for pictures> (in apps/ios)
// One iPhone and one iPad, Arabic and English. Each time three starts of the real app: opening page, scan and save, then closed and opened again.
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const [appPath, shots] = process.argv.slice(2).map(p => path.resolve(p)), BUNDLE = 'com.ert4000.mobile';
const sim = (args, env) => execFileSync('xcrun', ['simctl', ...args], { encoding: 'utf8', env: { ...process.env, ...env }, timeout: 900000, maxBuffer: 64e6 });
const note = (level, text) => console.log(`::${level} title=apps-ios::${text.replace(/%/g, '%25').replace(/\s+/g, ' ').slice(0, 1500)}`);
const wait = ms => new Promise(r => setTimeout(r, ms));
fs.mkdirSync(shots, { recursive: true });

const all = Object.entries(JSON.parse(sim(['list', 'devices', 'available', '-j'])).devices).filter(([r]) => r.includes('iOS'))
  .sort(([a], [b]) => b.localeCompare(a, 'en', { numeric: true })).flatMap(([r, l]) => l.map(d => ({ ...d, ios: r.split('iOS-')[1].replace('-', '.') })));
const devices = [all.find(d => /^iPhone \d+$/.test(d.name)) || all.find(d => d.name.startsWith('iPhone')), all.find(d => d.name.startsWith('iPad'))].filter(Boolean);
if (devices.length < 2) { note('error', 'no iPhone or no iPad simulator on this machine'); process.exit(1); }

async function start(d, lang, step) {
  const answer = path.join(sim(['get_app_container', d.udid, BUNDLE, 'data']).trim(), 'Documents/ert-test.json'); fs.rmSync(answer, { force: true }); fs.rmSync(answer + '.state', { force: true });
  sim(['launch', '--terminate-running-process', d.udid, BUNDLE], { SIMCTL_CHILD_ERT_TEST_SCRIPT: fs.readFileSync('test/app-test.js', 'utf8'), SIMCTL_CHILD_ERT_TEST_STEP: step, SIMCTL_CHILD_ERT_TEST_LANG: lang });
  for (const t = Date.now(); !fs.existsSync(answer) && Date.now() - t < (fs.existsSync(answer + '.state') ? 330000 : 120000);) await wait(1000);
  sim(['io', d.udid, 'screenshot', path.join(shots, `${d.name.replace(/[^\w]+/g, '-')}-${lang}-${step}.png`)]);
  if (!fs.existsSync(answer)) {
    const state = fs.existsSync(answer + '.state') ? fs.readFileSync(answer + '.state', 'utf8') : 'the test did not start';
    let log = ''; try { log = sim(['spawn', d.udid, 'log', 'show', '--last', '7m', '--style', 'compact', '--predicate', 'process == "App" AND (messageType == error OR messageType == fault OR eventMessage CONTAINS "ERT_TEST")']); } catch (e) { log = e.message; }
    console.log(log.split('\n').slice(0, 60).map(l => l.slice(0, 300)).join('\n'));
    throw new Error(`${step}: the app gave no answer. Last state: ${state}`);
  }
  const r = JSON.parse(fs.readFileSync(answer, 'utf8'));
  sim(['terminate', d.udid, BUNDLE]);
  if (r.fail || (r.errors || []).length) throw new Error(`${step}: ${r.fail || 'page errors'} ${(r.errors || []).slice(0, 4).join(' | ')}`);
  return r;
}

let ok = true;
for (const d of devices) {
  sim(['boot', d.udid]); sim(['bootstatus', d.udid, '-b']);
  for (const lang of ['ar', 'en']) {
    const where = `${d.name}, iOS ${d.ios}, ${lang}`;
    try {
      sim(['install', d.udid, appPath]); sim(['privacy', d.udid, 'grant', 'location', BUNDLE]); sim(['location', d.udid, 'set', '30.0444,31.2357']);
      const a = await start(d, lang, 'open'), b = await start(d, lang, 'scan'), c = await start(d, lang, 'resume');
      if (JSON.stringify(b.state) !== JSON.stringify(c.state)) throw new Error(`session did not come back: ${JSON.stringify(b.state)} -> ${JSON.stringify(c.state)}`);
      note('notice', `${where}: opened to 100% after ${a.openedAfter} s, closed and reopened, session came back (${c.state.i} of ${c.state.n} readings), no page errors, ${a.net + b.net + c.net} refused network answers`);
      if (lang === 'ar') note('notice', `${where}: ${JSON.stringify(a.page)} ${JSON.stringify(a.has)}`);
    } catch (e) { ok = false; note('error', `${where}: ${e.message}`); if (/no answer/.test(e.message)) process.exit(1); }
    try { sim(['uninstall', d.udid, BUNDLE]); } catch (_) {}
  }
  sim(['shutdown', d.udid]);
}
process.exit(ok ? 0 : 1);
