// Opens the copied program in the Chrome of the machine: node apps/shared/page-check.mjs <copy> <folder for screenshots>
// Arabic, then English: boots to 100% without page errors, scans, closes the browser, opens it again without the server, resumes.
// It proves the page on this system, not a built app, real map tiles, GPS or an instrument.
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { chromium } from 'playwright-core';

const [copy, shots] = process.argv.slice(2).map(p => path.resolve(p));
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.webmanifest': 'application/manifest+json' };
const note = (level, text) => console.log(process.env.GITHUB_ACTIONS ? `::${level} title=apps-check ${process.platform}::${text}` : `${level}: ${text}`);
const need = (ok, text) => { if (!ok) throw new Error(text); };

function serve(port = 0) {
  const s = http.createServer((q, r) => {
    const f = path.join(copy, decodeURIComponent(new URL(q.url, 'http://x').pathname).replace(/\/$/, '/index.html'));
    if (!f.startsWith(copy + path.sep) || !fs.existsSync(f)) { r.writeHead(404).end(); return; }
    r.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
  });
  return new Promise(ok => s.listen(port, '127.0.0.1', () => ok(s)));
}
const stop = s => new Promise(ok => { s.closeAllConnections(); s.close(ok); });

async function run(lang) {
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'ert-'));
  let server = await serve(); const url = `http://127.0.0.1:${server.address().port}/index.html`, errors = [];
  const open = async () => {
    const b = await chromium.launchPersistentContext(profile, { channel: process.env.CHROME_PATH ? undefined : 'chrome', executablePath: process.env.CHROME_PATH, viewport: { width: 1280, height: 720 } });
    await b.route(u => u.hostname !== '127.0.0.1', r => r.abort()); // only our own files; the result does not depend on the network
    const p = b.pages()[0] || await b.newPage();
    p.on('pageerror', e => errors.push(e.message));
    // The map writes an error for every tile that the line above refuses; a file of our own that fails is caught by its address below
    p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|TypeError: Failed to fetch|Offline tile unavailable/.test(m.text())) errors.push(m.text()); });
    p.on('requestfailed', r => { if (new URL(r.url()).hostname === '127.0.0.1') errors.push(`failed: ${r.url()}`); });
    p.on('response', r => { if (r.status() >= 400 && new URL(r.url()).hostname === '127.0.0.1') errors.push(`${r.status()} ${r.url()}`); });
    await p.goto(url);
    await p.waitForFunction("getComputedStyle(document.getElementById('splashActions')).display!=='none'", null, { timeout: 90000 });
    return [b, p];
  };
  try {
    let [b, p] = await open();
    if (lang !== 'ar') { await p.evaluate(l => setLanguage(l), lang); await p.waitForTimeout(500); }
    await p.screenshot({ path: path.join(shots, `${process.platform}-${lang}-open.png`) });
    await p.evaluate("enterApp('new_gps')"); await p.waitForTimeout(1000);
    await p.evaluate('S.scanIdx = 7; S.unsaved = true; saveLastSession()');
    const seen = () => p.evaluate("({ n: S.readings.length, i: S.scanIdx, count: S.count, dir: document.documentElement.dir, lang: document.documentElement.lang })");
    const before = await seen(); need(before.n > 7, 'no readings');
    need(before.dir === (lang === 'ar' ? 'rtl' : 'ltr') && before.lang.startsWith(lang), 'language not applied: ' + JSON.stringify(before));
    await p.evaluate(async () => { await navigator.serviceWorker.ready; });
    await p.waitForFunction("navigator.serviceWorker.controller", null, { timeout: 30000 });
    await p.waitForTimeout(500); await b.close();
    await stop(server); server = null; // second start: no server, so every file comes from the offline copy
    [b, p] = await open();
    await p.evaluate("enterApp('resume')"); await p.waitForTimeout(1000);
    const after = await seen();
    need(JSON.stringify(after) === JSON.stringify(before), `session did not come back: ${JSON.stringify(before)} -> ${JSON.stringify(after)}`);
    await p.screenshot({ path: path.join(shots, `${process.platform}-${lang}-resumed.png`) });
    const version = b.browser()?.version() || await p.evaluate('navigator.userAgent.match(/Chrome\\/([\\d.]+)/)[1]');
    await b.close(); need(!errors.length, 'page errors: ' + errors.slice(0, 5).join(' | '));
    note('notice', `${lang}: opened to 100%, reopened offline, session came back (${after.i} of ${after.n} readings), no page errors, Chrome ${version}`);
    return true;
  } catch (e) { note('error', `${lang}: ${String(e.message).replace(/\s+/g, ' ').slice(0, 600)} ${errors.slice(0, 3).join(' | ')}`); return false; }
  finally { if (server) await stop(server); }
}

fs.mkdirSync(shots, { recursive: true });
let ok = true; for (const l of ['ar', 'en']) ok = await run(l) && ok;
process.exit(ok ? 0 : 1);
