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

async function bootWindowsShell(opts = {}) {
  const contents = new EventEmitter();
  contents.setWindowOpenHandler = fn => { contents.open = fn; };
  contents.executeJavaScript = opts.executeJavaScript || (async () => ({}));
  contents.getURL = opts.getURL || (() => 'http://127.0.0.1:4312/index.html');

  let permCheck, permReq, devPerm;
  const ses = Object.assign(new EventEmitter(), {
    setPermissionCheckHandler: fn => { permCheck = fn; },
    setPermissionRequestHandler: fn => { permReq = fn; },
    setDevicePermissionHandler: fn => { devPerm = fn; }
  });
  const ipcHandlers = new Map();
  const ipcOnHandlers = new Map();
  const shortcuts = new Map();
  const loginCalls = [];
  const execCalls = [];
  const dialogCalls = [];
  const appState = { quitCalled: 0, relaunchCalls: 0, exitCodes: [] };
  const winState = { fullScreen: false, kiosk: false, alwaysOnTop: false, menuVisible: true, minimized: false, focused: 0, restored: 0, closed: 0, opts: null };

  const app = new EventEmitter();
  app.whenReady = () => ({ then(fn) { ready = fn(); } });
  app.getPath = name => opts.userDataDir || tmpdir();
  app.setPath = () => {};
  app.getVersion = () => '1.0.0';
  app.isPackaged = false;
  app.quit = () => { appState.quitCalled++; };
  app.exit = code => { appState.exitCodes.push(code); };
  app.relaunch = () => { appState.relaunchCalls++; };
  app.setLoginItemSettings = s => { loginCalls.push(s); };
  app.requestSingleInstanceLock = () => opts.singleInstanceLock !== false;

  let ready;
  class BrowserWindow {
    constructor(o) {
      winState.opts = o;
      this.webContents = contents;
      this._ev = new EventEmitter();
      this.on = (...a) => this._ev.on(...a);
      this.emit = (...a) => this._ev.emit(...a);
    }
    loadURL(url) { this.loadedUrl = url; return Promise.resolve(); }
    isDestroyed() { return false; }
    isMinimized() { return winState.minimized; }
    restore() { winState.minimized = false; winState.restored++; }
    focus() { winState.focused++; }
    isFullScreen() { return winState.fullScreen; }
    setFullScreen(v) { winState.fullScreen = !!v; }
    isKiosk() { return winState.kiosk; }
    setKiosk(v) { winState.kiosk = !!v; }
    setAlwaysOnTop(v) { winState.alwaysOnTop = !!v; }
    setMenuBarVisibility(v) { winState.menuVisible = !!v; }
    setFullScreenable() {}
    close() { winState.closed++; this._ev.emit('close', { preventDefault() {} }); }
  }

  const electron = {
    app,
    BrowserWindow,
    session: { defaultSession: ses },
    shell: { openExternal: async () => {} },
    dialog: {
      showMessageBox: async (_win, cfg) => {
        dialogCalls.push(cfg);
        return typeof opts.dialogResponse === 'function' ? opts.dialogResponse(cfg) : { response: opts.dialogResponse ?? 0 };
      }
    },
    ipcMain: {
      handle: (ch, fn) => ipcHandlers.set(ch, fn),
      on: (ch, fn) => ipcOnHandlers.set(ch, fn)
    },
    globalShortcut: {
      register: (accel, fn) => { shortcuts.set(accel, fn); return true; },
      unregisterAll: () => { shortcuts.clear(); }
    }
  };
  const http = {
    createServer() {
      return Object.assign(new EventEmitter(), {
        address: () => ({ port: 4312 }),
        listen: (_p, _h, cb) => cb(),
        close() {}
      });
    }
  };
  const childProcess = {
    execFile: (cmd, args, _o, cb) => {
      execCalls.push({ cmd, args });
      if (opts.mockExecFile) return opts.mockExecFile(cmd, args, cb);
      if (typeof cb === 'function') cb(null, '', '');
      return { on() {} };
    }
  };
  const realFs = {
    existsSync: opts.existsSync || (() => false),
    readFileSync: opts.readFileSync || (() => ''),
    writeFileSync: opts.writeFileSync || (() => {}),
    mkdirSync: () => {},
    statSync: () => ({ isDirectory: () => false })
  };
  const __dirname = join(apps, 'windows');
  runInNewContext(readFileSync(join(__dirname, 'main.js'), 'utf8'), {
    __dirname, URL, console, setTimeout, clearTimeout,
    process: { env: opts.env || {}, platform: opts.platform || 'win32', execPath: 'C:\\ERT\\ERT.exe', argv: opts.argv || [] },
    require: id => ({
      electron,
      'node:http': http,
      'node:path': { join, resolve: (...a) => join(...a), dirname: p => p.replace(/[\\/][^\\/]*$/, ''), extname: p => (p.match(/\.[^.]+$/) || [''])[0] },
      'node:fs': realFs,
      'node:child_process': childProcess
    })[id]
  });
  await ready;
  return { app, contents, ses, permCheck, permReq, devPerm, ipcHandlers, ipcOnHandlers, shortcuts, loginCalls, execCalls, dialogCalls, appState, winState };
}

test('W1: COM port picker sorts USB-UART first, supports cancel, and gates permissions by isAppUrl', async () => {
  const portList = [
    { portId: 'bt1', portName: 'COM8', displayName: 'Standard Serial over Bluetooth link' },
    { portId: 'gen1', portName: 'COM3', displayName: 'Communications Port' },
    { portId: 'usb1', portName: 'COM5', displayName: 'USB-SERIAL CH340 (COM5)' }
  ];
  const shellPick = await bootWindowsShell({ dialogResponse: 0 });
  const local = 'http://127.0.0.1:4312/index.html';
  const foreigns = ['https://evil.example/', 'http://127.0.0.1:43127/index.html', 'file:///tmp/x.html'];

  // Allowed permissions for app origin, denied for clipboard-read and foreign origins
  for (const p of ['serial', 'usb', 'hid', 'bluetooth', 'geolocation', 'clipboard-sanitized-write']) {
    assert.equal(shellPick.permCheck(null, p, local), true, `perm ${p} should be allowed for app`);
    await new Promise(res => shellPick.permReq(null, p, ok => { assert.equal(ok, true); res(); }, { requestingUrl: local }));
  }
  assert.equal(shellPick.permCheck(null, 'clipboard-read', local), false, 'clipboard-read must be denied');
  for (const bad of foreigns) {
    assert.equal(shellPick.permCheck(null, 'serial', bad), false, `serial must be denied for ${bad}`);
    assert.equal(shellPick.devPerm({ deviceType: 'usb', origin: bad }), false, `usb device must be denied for ${bad}`);
  }
  assert.equal(shellPick.devPerm({ deviceType: 'serial', origin: 'http://127.0.0.1:4312' }), true);
  assert.equal(shellPick.devPerm({ deviceType: 'hid', origin: 'http://127.0.0.1:4312' }), true);

  // Foreign webContents rejected on select-serial-port
  let rejectedId = 'unset';
  shellPick.ses.emit('select-serial-port', { preventDefault() {} }, portList, { getURL: () => 'https://evil.example/' }, id => { rejectedId = id; });
  assert.equal(rejectedId, '');

  // USB-UART sorted first and selected when user picks button 0
  const picked = await new Promise(res => {
    shellPick.ses.emit('select-serial-port', { preventDefault() {} }, portList, { getURL: () => local }, res);
  });
  assert.equal(picked, 'usb1');
  assert.match(shellPick.dialogCalls[0].buttons[0], /COM5.*CH340/);
  assert.match(shellPick.dialogCalls[0].buttons[2], /Bluetooth/);

  // Cancel button returns empty string
  const shellCancel = await bootWindowsShell({ dialogResponse: cfg => ({ response: cfg.cancelId }) });
  const cancelled = await new Promise(res => {
    shellCancel.ses.emit('select-serial-port', { preventDefault() {} }, portList, { getURL: () => local }, res);
  });
  assert.equal(cancelled, '');
});

test('W2: Windows Location Service runs only after explicit user action from app origin', async () => {
  const s = await bootWindowsShell({
    platform: 'win32',
    mockExecFile: (_cmd, _args, cb) => {
      cb(null, JSON.stringify({ lat: 30.0444, lon: 31.2357, acc: 18.5, alt: 23 }), '');
      return { on() {} };
    }
  });
  const handler = s.ipcHandlers.get('ert-get-location');
  assert.ok(handler, 'ert-get-location handler must exist');

  // Without userInitiated flag -> zero PowerShell calls
  const noClick = await handler({ senderFrame: { url: 'http://127.0.0.1:4312/index.html' } }, {});
  assert.equal(noClick.ok, false);
  assert.equal(s.execCalls.length, 0);

  // Foreign origin -> zero PowerShell calls even with userInitiated: true
  const badOrigin = await handler({ senderFrame: { url: 'https://evil.example/' } }, { userInitiated: true });
  assert.equal(badOrigin.ok, false);
  assert.equal(s.execCalls.length, 0);

  // Valid click from app origin -> returns source & accuracy
  const ok = await handler({ senderFrame: { url: 'http://127.0.0.1:4312/index.html' } }, { userInitiated: true });
  assert.equal(ok.ok, true);
  assert.equal(ok.source, 'windows-location-service');
  assert.equal(ok.coords.accuracy, 18.5);
  assert.equal(s.execCalls.length, 1);
  assert.equal(s.execCalls[0].cmd, 'powershell.exe');
});

test('W3: single instance, min 1280x720, F11/Esc fullscreen, and save-before-quit', async () => {
  // When lock denied -> quits immediately without creating BrowserWindow
  const denied = await bootWindowsShell({ singleInstanceLock: false });
  assert.equal(denied.appState.quitCalled, 1);
  assert.equal(denied.winState.opts, null);

  let savedCount = 0;
  let modalOpen = false;
  const s = await bootWindowsShell({
    executeJavaScript: async (expr) => {
      if (expr.includes('saveLastSession')) { savedCount++; return true; }
      if (expr.includes('#modalBg.open')) return modalOpen;
      return {};
    }
  });
  assert.equal(s.winState.opts.minWidth, 1280);
  assert.equal(s.winState.opts.minHeight, 720);

  // second-instance restores minimized window and focuses it
  s.winState.minimized = true;
  s.app.emit('second-instance');
  assert.equal(s.winState.minimized, false);
  assert.equal(s.winState.restored, 1);
  assert.equal(s.winState.focused, 1);

  // F11 toggles fullscreen on & off
  s.contents.emit('before-input-event', { preventDefault() {} }, { type: 'keyDown', key: 'F11' });
  assert.equal(s.winState.fullScreen, true);
  // Esc keeps fullscreen while a modal is open
  modalOpen = true;
  s.contents.emit('before-input-event', { preventDefault() {} }, { type: 'keyDown', key: 'Escape' });
  await new Promise(r => setTimeout(r, 15));
  assert.equal(s.winState.fullScreen, true);
  // Esc exits fullscreen when no modal is open
  modalOpen = false;
  s.contents.emit('before-input-event', { preventDefault() {} }, { type: 'keyDown', key: 'Escape' });
  await new Promise(r => setTimeout(r, 15));
  assert.equal(s.winState.fullScreen, false);

  // quit IPC saves before quitting (and refuses foreign origin)
  const quitHandler = s.ipcHandlers.get('ert-quit-app');
  const bad = await quitHandler({ senderFrame: { url: 'https://evil.example/' } });
  assert.equal(bad.ok, false);
  assert.equal(savedCount, 0);
  const ok = await quitHandler({ senderFrame: { url: 'http://127.0.0.1:4312/index.html' } });
  assert.equal(ok.ok, true);
  assert.equal(savedCount, 1);
  assert.equal(s.appState.quitCalled, 1);
});

test('W4: auto-start and kiosk mode are OFF by default and emergency shortcut exits kiosk', async () => {
  let savedRaw = '';
  const s = await bootWindowsShell({
    existsSync: p => p.endsWith('ert-desktop-config.json') && Boolean(savedRaw),
    readFileSync: () => savedRaw,
    writeFileSync: (_p, data) => { savedRaw = data; }
  });
  const localEv = { senderFrame: { url: 'http://127.0.0.1:4312/index.html' } };
  const badEv = { senderFrame: { url: 'https://evil.example/' } };

  const init = await s.ipcHandlers.get('ert-get-config')(localEv);
  assert.equal(init.ok, true);
  assert.equal(init.config.autoStart, false);
  assert.equal(init.config.kioskMode, false);
  assert.equal(s.winState.kiosk, false);
  assert.equal(s.loginCalls.at(-1).openAtLogin, false);

  // Foreign origin cannot read/write config
  assert.equal((await s.ipcHandlers.get('ert-set-config')(badEv, { kioskMode: true })).ok, false);
  assert.equal((await s.ipcHandlers.get('ert-get-status')(badEv)).ok, false);

  // Enable auto-start + kiosk
  const upd = await s.ipcHandlers.get('ert-set-config')(localEv, { autoStart: true, kioskMode: true });
  assert.equal(upd.ok, true);
  assert.equal(s.winState.kiosk, true);
  assert.equal(s.winState.fullScreen, true);
  assert.equal(s.loginCalls.at(-1).openAtLogin, true);
  assert.deepEqual(Array.from(s.loginCalls.at(-1).args), ['--kiosk']);
  assert.match(savedRaw, /"kioskMode": true/);

  const st = await s.ipcHandlers.get('ert-get-status')(localEv);
  assert.equal(st.escapeShortcut, 'Ctrl+Shift+Alt+X');

  // Emergency exit shortcut clears kiosk and restores window
  const escFn = s.shortcuts.get('CommandOrControl+Shift+Alt+X');
  assert.ok(escFn, 'emergency escape shortcut must be registered');
  escFn();
  assert.equal(s.winState.kiosk, false);
  assert.equal(s.winState.fullScreen, false);
  assert.equal(JSON.parse(savedRaw).kioskMode, false);
});

test('W5: OS power actions require app origin, idle saved state, and confirmation (mocked commands only)', async () => {
  let pageState = { scanning: false, unsaved: false };
  let confirmReply = 0;
  const s = await bootWindowsShell({
    platform: 'win32',
    dialogResponse: () => ({ response: confirmReply }),
    executeJavaScript: async (expr) => {
      if (expr.includes('S.scanning')) return pageState;
      return true;
    }
  });
  const power = s.ipcHandlers.get('ert-power');
  const localEv = { senderFrame: { url: 'http://127.0.0.1:4312/index.html' } };
  const badEv = { senderFrame: { url: 'https://evil.example/' } };

  // Foreign origin denied
  assert.equal((await power(badEv, 'shutdown')).ok, false);
  assert.equal(s.execCalls.length, 0);

  // Blocked while scanning
  pageState = { scanning: true, unsaved: false };
  confirmReply = 1;
  const rScan = await power(localEv, 'shutdown');
  assert.equal(rScan.ok, false);
  assert.equal(rScan.blocked, true);
  assert.equal(rScan.reason, 'scan_active');
  assert.equal(s.execCalls.length, 0);

  // Blocked while unsaved
  pageState = { scanning: false, unsaved: true };
  const rUnsaved = await power(localEv, 'restart_pc');
  assert.equal(rUnsaved.ok, false);
  assert.equal(rUnsaved.blocked, true);
  assert.equal(rUnsaved.reason, 'unsaved_work');
  assert.equal(s.execCalls.length, 0);

  // Cancelled when user declines confirmation dialog
  pageState = { scanning: false, unsaved: false };
  confirmReply = 0;
  const rCancel = await power(localEv, 'shutdown');
  assert.equal(rCancel.ok, false);
  assert.equal(rCancel.cancelled, true);
  assert.equal(s.execCalls.length, 0);

  // Allowed after confirm + idle + saved (mocked execFile only)
  confirmReply = 1;
  assert.equal((await power(localEv, 'shutdown')).ok, true);
  assert.equal((await power(localEv, 'restart_pc')).ok, true);
  assert.equal((await power(localEv, 'sleep')).ok, true);
  assert.equal((await power(localEv, 'lock')).ok, true);
  assert.deepEqual(
    s.execCalls.map(c => [c.cmd, ...Array.from(c.args)]),
    [
      ['shutdown', '/s', '/t', '0'],
      ['shutdown', '/r', '/t', '0'],
      ['rundll32.exe', 'powrprof.dll,SetSuspendState', '0,1,0'],
      ['rundll32.exe', 'user32.dll,LockWorkStation']
    ]
  );
});

test('W6: x64 & ia32 Windows targets use package.json version only and write SHA256SUMS.txt', async (t) => {
  const { createHash } = await import('node:crypto');
  const pkg = JSON.parse(readFileSync(join(apps, 'windows/package.json'), 'utf8'));
  assert.match(pkg.scripts.pack, /--x64/);
  assert.match(pkg.scripts.pack, /--ia32/);
  assert.equal(pkg.build.buildVersion, undefined, 'no duplicate buildVersion field allowed');
  assert.match(pkg.build.nsis.artifactName, /\$\{version\}/);
  assert.match(pkg.build.portable.artifactName, /\$\{version\}/);
  assert.ok(!pkg.build.nsis.artifactName.includes(pkg.version));
  assert.ok(!pkg.build.portable.artifactName.includes(pkg.version));

  const dir = mkdtempSync(join(tmpdir(), 'ert-w6-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  writeFileSync(join(dir, 'a-x64.exe'), 'alpha-binary');
  writeFileSync(join(dir, 'b-ia32.exe'), 'beta-binary');
  execFileSync(process.execPath, [join(apps, 'windows/scripts/write-checksums.mjs'), dir]);
  const sums = readFileSync(join(dir, 'SHA256SUMS.txt'), 'utf8').trim().split('\n');
  const ver = readFileSync(join(dir, 'VERSION.txt'), 'utf8').trim();
  assert.equal(ver, pkg.version);
  assert.deepEqual(sums, [
    `${createHash('sha256').update('alpha-binary').digest('hex')}  a-x64.exe`,
    `${createHash('sha256').update('beta-binary').digest('hex')}  b-ia32.exe`
  ]);
});

test('W8: merged install guide, read-only COM checker, and ERT_DESKTOP API spec in apps-plan', () => {
  const repoRoot = join(apps, '..');
  const guide = readFileSync(join(repoRoot, 'docs/reviews/install-guide.md'), 'utf8');
  const bat = readFileSync(join(apps, 'windows/drivers/check-drivers.bat'), 'utf8');
  const plan = readFileSync(join(repoRoot, 'docs/apps-plan.md'), 'utf8');

  assert.match(guide, /## Android/);
  assert.match(guide, /## Windows/);
  assert.match(guide, /## iPhone/);
  assert.match(guide, /Ctrl \+ Shift \+ Alt \+ X/);
  assert.match(guide, /2027-01-02/);
  assert.match(guide, /CH341SER_EXE\.html/);
  assert.match(guide, /pl2303gt/);
  assert.doesNotMatch(guide, /ShowProduct\.aspx\?p_id=225/, 'dead Prolific 404 link must not remain');

  assert.match(bat, /Win32_PnPEntity/);
  assert.doesNotMatch(bat, /ExecutionPolicy\s+Bypass/i, 'must not bypass PowerShell execution policy');
  assert.doesNotMatch(bat, /\breg\s+add\b/i, 'COM checker must be strictly read-only');

  for (const fn of ['getLocation', 'quit', 'getConfig', 'setConfig', 'getStatus', 'power']) {
    assert.match(plan, new RegExp(`ERT_DESKTOP\\.${fn}\\b`), `apps-plan must document ERT_DESKTOP.${fn}`);
  }
});

test('A1: Android immersive fullscreen and hardware acceleration preserve keyboard, back button, and file picker', (t) => {
  const cwd = mkdtempSync(join(tmpdir(), 'ert-a1-'));
  t.after(() => rmSync(cwd, { recursive: true, force: true }));
  const src = join(cwd, 'android/app/src/main');
  mkdirSync(src, { recursive: true });
  writeFileSync(join(src, 'AndroidManifest.xml'), '<manifest><application android:label="ERT"></application></manifest>');
  const runOnce = () => {
    execFileSync(process.execPath, [join(apps, 'android/scripts/configure-android.mjs')], { cwd });
    return {
      manifest: readFileSync(join(src, 'AndroidManifest.xml'), 'utf8'),
      java: readFileSync(join(src, 'java/com/ert4000/mobile/MainActivity.java'), 'utf8')
    };
  };
  const first = runOnce();
  const second = runOnce();
  assert.equal(second.manifest, first.manifest, 'manifest patch must be idempotent');
  assert.equal(second.java, first.java, 'MainActivity generation must be idempotent');

  assert.match(first.manifest, /<application\b[^>]*android:hardwareAccelerated="true"/);
  assert.match(first.java, /WindowInsetsController/);
  assert.match(first.java, /BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE/);
  assert.match(first.java, /SOFT_INPUT_ADJUST_RESIZE/);
  assert.match(first.java, /LAYER_TYPE_HARDWARE/);
  assert.match(first.java, /setDomStorageEnabled\(true\)/);
  assert.match(first.java, /setDatabaseEnabled\(true\)/);
  assert.match(first.java, /OnBackPressedCallback/);
  assert.match(first.java, /setGeolocationEnabled\(true\)/);
  assert.doesNotMatch(first.java, /FLAG_LAYOUT_NO_LIMITS/, 'FLAG_LAYOUT_NO_LIMITS breaks soft keyboard adjustResize');
  assert.doesNotMatch(first.java, /setWebChromeClient\s*\(/, 'must keep Capacitor WebChromeClient for file picker');
});


