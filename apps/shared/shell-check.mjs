// Run with node --test apps/shared/shell-check.mjs. No SDK or device required.
import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { runInNewContext } from 'node:vm';
import { fileURLToPath } from 'node:url';
import { EventEmitter } from 'node:events';

const apps = fileURLToPath(new URL('../', import.meta.url));

test('Generated activity retains Capacitor file picker and GPS', t => {
  const cwd = mkdtempSync(join(tmpdir(), 'ert-android-'));
  t.after(() => rmSync(cwd, { recursive: true, force: true }));
  const src = join(cwd, 'android/app/src/main');
  mkdirSync(src, { recursive: true });
  writeFileSync(join(src, 'AndroidManifest.xml'), '<manifest><application/></manifest>');
  const generate = () => {
    execFileSync(process.execPath, [join(apps, 'android/scripts/configure-android.mjs')], { cwd });
    return readFileSync(join(src, 'java/com/ert4000/mobile/MainActivity.java'), 'utf8');
  };
  const java = generate();
  assert.equal(generate(), java);
  assert.match(java, /extends BridgeActivity/);
  assert.match(java, /setGeolocationEnabled\(true\)/);
  assert.doesNotMatch(java, /setWebChromeClient\s*\(/);
});

test('Window opening and navigation use the exact local origin', async () => {
  const external = [];
  const contents = new EventEmitter();
  contents.setWindowOpenHandler = fn => { contents.open = fn; };
  let ready;
  const app = new EventEmitter();
  app.whenReady = () => ({ then(fn) { ready = fn(); } });
  const electron = {
    app,
    BrowserWindow: class {
      webContents = contents;
      loadURL(url) { assert.equal(url, 'http://127.0.0.1:4312/index.html'); }
    },
    session: { defaultSession: Object.assign(new EventEmitter(), {
      setPermissionCheckHandler() {}, setDevicePermissionHandler() {}
    }) },
    shell: { openExternal: async url => external.push(url) }
  };
  const http = { createServer() {
    return Object.assign(new EventEmitter(), {
      address: () => ({ port: 4312 }),
      listen: (port, host, callback) => callback()
    });
  } };
  const __dirname = join(apps, 'windows');
  runInNewContext(readFileSync(join(__dirname, 'main.js'), 'utf8'), {
    __dirname, URL, console, process: { env: {} },
    require: id => ({ electron, 'node:http': http, 'node:path': { join }, 'node:fs': {} })[id]
  });
  await ready;
  const local = 'http://127.0.0.1:4312';
  for (const [url, allowed] of [
    [local + '/report?test=1', true], [local + '7/', false],
    ['https://127.0.0.1:4312/', false], ['invalid', false], ['file:///tmp/', false]
  ]) {
    assert.equal(contents.open({ url }).action, allowed ? 'allow' : 'deny');
    let prevented = false;
    contents.emit('will-navigate', { preventDefault() { prevented = true; } }, url);
    assert.equal(prevented, !allowed);
  }
  assert.deepEqual(external, [local + '7/', local + '7/', 'https://127.0.0.1:4312/', 'https://127.0.0.1:4312/']);
});
