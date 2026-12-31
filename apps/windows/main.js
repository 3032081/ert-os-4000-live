const { app, BrowserWindow, shell, session, ipcMain, globalShortcut, dialog } = require('electron');
const { execFile } = require('node:child_process');
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');

const WWW_DIR = path.join(__dirname, 'www');
const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.json': 'application/json; charset=utf-8',
  '.webmanifest': 'application/manifest+json; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8'
};

if (process.env.ERT_USER_DATA) {
  app.setPath('userData', process.env.ERT_USER_DATA);
}

// Maximum UI responsiveness & hardware GPU acceleration on Windows
app.commandLine.appendSwitch('ignore-gpu-blocklist');
app.commandLine.appendSwitch('enable-gpu-rasterization');
app.commandLine.appendSwitch('enable-zero-copy');
app.commandLine.appendSwitch('disable-background-timer-throttling');

const isTestRun = process.env.ERT_SESSION_TEST === '1' || process.env.ERT_SESSION_TEST === '2' || process.env.ERT_SMOKE_TEST === '1';

function configPath() {
  return path.join(app.getPath('userData'), 'ert-desktop-config.json');
}

function loadDesktopConfig() {
  const defaults = { kioskMode: false, autoStart: false, alwaysOnTop: false };
  try {
    const raw = fs.readFileSync(configPath(), 'utf8');
    const parsed = JSON.parse(raw);
    return { ...defaults, ...parsed };
  } catch (_) {
    return defaults;
  }
}

function saveDesktopConfig(cfg) {
  try {
    fs.mkdirSync(path.dirname(configPath()), { recursive: true });
    fs.writeFileSync(configPath(), JSON.stringify(cfg, null, 2), 'utf8');
  } catch (_) {}
}

function applyAutoStart(cfg) {
  if (isTestRun) return;
  try {
    if (process.platform === 'win32' || process.platform === 'darwin') {
      const args = cfg.kioskMode ? ['--kiosk'] : [];
      app.setLoginItemSettings({
        openAtLogin: !!cfg.autoStart,
        path: process.execPath,
        args
      });
    }
  } catch (_) {}
}

function applyWindowKiosk(win, cfg) {
  if (!win || win.isDestroyed() || isTestRun) return;
  const k = !!cfg.kioskMode;
  try {
    win.setAlwaysOnTop(k || !!cfg.alwaysOnTop, k ? 'screen-saver' : 'normal');
    win.setKiosk(k);
    win.setFullScreen(k);
    win.setMenuBarVisibility(!k);
    if (!k) {
      win.setFullScreenable(true);
    }
  } catch (_) {}
}

function runWinCmd(cmd, args) {
  return new Promise((resolve) => {
    try {
      execFile(cmd, args, { windowsHide: true }, (err) => {
        if (err) resolve({ ok: false, error: err.message });
        else resolve({ ok: true });
      });
    } catch (e) {
      resolve({ ok: false, error: String(e && e.message || e) });
    }
  });
}

function startStaticServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const urlPath = (req.url || '/').split('?')[0];
      const rel = urlPath === '/' ? 'index.html' : urlPath.replace(/^\/+/, '');
      const full = path.resolve(WWW_DIR, rel);
      if (!full.startsWith(WWW_DIR) || !fs.existsSync(full) || fs.statSync(full).isDirectory()) {
        res.writeHead(404);
        res.end('Not found');
        return;
      }
      const ext = path.extname(full).toLowerCase();
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
      fs.createReadStream(full).pipe(res);
    });
    server.once('error', () => {
      server.listen(0, '127.0.0.1', () => resolve(server));
    });
    server.listen(43127, '127.0.0.1', () => resolve(server));
  });
}

let mainWin = null;
let staticSrv = null;
let desktopCfg = { kioskMode: false, autoStart: false, alwaysOnTop: false };

async function waitForCondition(webContents, expr, timeoutMs = 60000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    const ok = await webContents.executeJavaScript(`Boolean(${expr})`);
    if (ok) return;
    await new Promise(r => setTimeout(r, 250));
  }
  throw new Error(`Timed out waiting for: ${expr}`);
}

async function createWindow() {
  desktopCfg = loadDesktopConfig();
  if (process.argv.includes('--kiosk')) {
    desktopCfg.kioskMode = true;
  }
  applyAutoStart(desktopCfg);

  staticSrv = await startStaticServer();
  const { port } = staticSrv.address();
  const baseUrl = `http://127.0.0.1:${port}`;
  const sessionTestMode = process.env.ERT_SESSION_TEST;
  const errors = [];

  if (sessionTestMode && port !== 43127) {
    throw new Error(`Expected fixed port 43127 for session test, got ${port}`);
  }

  const ses = session.defaultSession;
  const ALLOWED_PERMS = new Set(['serial', 'usb', 'hid', 'bluetooth', 'geolocation', 'clipboard-read', 'clipboard-sanitized-write']);
  const ALLOWED_DEVS = new Set(['serial', 'usb', 'hid', 'bluetooth']);
  ses.setPermissionCheckHandler((_wc, permission) => ALLOWED_PERMS.has(permission));
  ses.setPermissionRequestHandler((_wc, permission, callback) => {
    callback(ALLOWED_PERMS.has(permission));
  });
  ses.setDevicePermissionHandler((details) => ALLOWED_DEVS.has(details.deviceType));
  ses.on('select-serial-port', (event, portList, _wc, callback) => {
    event.preventDefault();
    if (!portList || !portList.length) {
      callback('');
      return;
    }
    if (isTestRun) {
      callback(portList[0].portId);
      return;
    }
    const score = (p) => {
      const s = `${p.displayName || ''} ${p.portName || ''}`.toLowerCase();
      if (/ch340|ch341|cp210|ftdi|ft232|stm32|esp32|arduino|silicon labs|wch|usb serial/.test(s)) return 0;
      if (/bluetooth|intel.*sol|standard serial/.test(s)) return 2;
      return 1;
    };
    const sorted = [...portList].sort((a, b) => score(a) - score(b));
    if (sorted.length === 1) {
      callback(sorted[0].portId);
      return;
    }
    const labels = sorted.map((p) => `${p.portName || 'COM?'} — ${p.displayName || 'Serial Device'}`);
    const cancelIdx = labels.length;
    dialog.showMessageBox(mainWin, {
      type: 'question',
      title: 'اختر منفذ الميكروكنترولر / Select COM Port',
      message: 'تم العثور على أكثر من منفذ تسلسلي. اختر المنفذ المتصل بالميكروكنترولر:',
      detail: 'نصيحة: اختر CH340 / CP210x / FTDI / STM32 / ESP32 وتجنّب منافذ Bluetooth الوهمية.',
      buttons: [...labels, 'إلغاء / Cancel'],
      defaultId: 0,
      cancelId: cancelIdx,
      noLink: true
    }).then((res) => {
      callback(res.response >= 0 && res.response < sorted.length ? sorted[res.response].portId : '');
    }).catch(() => callback(sorted[0].portId));
  });

  const useKiosk = !isTestRun && !!desktopCfg.kioskMode;
  const startFull = !isTestRun;
  mainWin = new BrowserWindow({
    width: 1366,
    height: 768,
    minWidth: 1024,
    minHeight: 680,
    title: 'ERT OS 4000',
    icon: path.join(__dirname, 'icon.png'),
    kiosk: useKiosk,
    fullscreen: startFull,
    frame: isTestRun,
    autoHideMenuBar: true,
    alwaysOnTop: useKiosk || !!desktopCfg.alwaysOnTop,
    backgroundColor: '#050a14',
    webPreferences: {
      contextIsolation: true,
      sandbox: true,
      nodeIntegration: false,
      preload: path.join(__dirname, 'preload.js')
    }
  });
  if (!isTestRun) {
    mainWin.setMenuBarVisibility(false);
    mainWin.webContents.on('before-input-event', (event, input) => {
      if (input.type !== 'keyDown') return;
      if (input.key === 'F11') {
        event.preventDefault();
        mainWin.setFullScreen(!mainWin.isFullScreen());
        return;
      }
      if (input.key === 'Escape' && (mainWin.isFullScreen() || mainWin.isKiosk())) {
        mainWin.webContents.executeJavaScript(
          "!!document.querySelector('#modalBg.open,#oskPanel.show,#aiSearchModal.show,#sndPanel:not([hidden])')"
        ).then((hasModal) => {
          if (!hasModal && mainWin && !mainWin.isDestroyed()) {
            if (mainWin.isKiosk()) mainWin.setKiosk(false);
            if (mainWin.isFullScreen()) mainWin.setFullScreen(false);
            if (desktopCfg.kioskMode) {
              desktopCfg.kioskMode = false;
              desktopCfg.alwaysOnTop = false;
              mainWin.setAlwaysOnTop(false);
              saveDesktopConfig(desktopCfg);
            }
          }
        }).catch(() => {});
      }
    });
  }

  // Safe engineer escape shortcut: Ctrl+Shift+Alt+X exits kiosk mode to Windows Desktop
  if (!isTestRun) {
    try {
      globalShortcut.register('CommandOrControl+Shift+Alt+X', () => {
        desktopCfg.kioskMode = false;
        desktopCfg.alwaysOnTop = false;
        saveDesktopConfig(desktopCfg);
        applyAutoStart(desktopCfg);
        applyWindowKiosk(mainWin, desktopCfg);
        if (process.platform === 'win32') {
          runWinCmd('explorer.exe', []);
        }
      });
    } catch (_) {}
  }

  mainWin.webContents.on('console-message', (_event, level, message) => {
    if (level === 3 && !/Failed to load resource|TypeError: Failed to fetch|Offline tile unavailable/.test(message)) {
      errors.push(`console.error: ${message}`);
    }
  });
  mainWin.webContents.on('render-process-gone', (_event, details) => {
    errors.push(`render-process-gone: ${details.reason}`);
  });
  mainWin.webContents.on('did-fail-load', (_event, errorCode, errorDescription, validatedURL) => {
    if (errorCode !== -3 && validatedURL && validatedURL.startsWith(baseUrl)) {
      errors.push(`did-fail-load: ${errorCode} ${errorDescription} (${validatedURL})`);
    }
  });
  mainWin.webContents.on('dom-ready', () => {
    mainWin.webContents.executeJavaScript(`
      if (!window.__ertTestErrors) {
        window.__ertTestErrors = [];
        window.addEventListener('error', (e) => window.__ertTestErrors.push(e.message || 'window.error'));
        window.addEventListener('unhandledrejection', (e) => window.__ertTestErrors.push(String(e.reason || 'unhandledrejection')));
      }
    `).catch(() => {});
  });

  mainWin.webContents.setWindowOpenHandler(({ url }) => {
    if (url.startsWith(baseUrl)) return { action: 'allow' };
    shell.openExternal(url);
    return { action: 'deny' };
  });

  mainWin.webContents.on('will-navigate', (event, url) => {
    if (!url.startsWith(baseUrl)) {
      event.preventDefault();
      shell.openExternal(url);
    }
  });

  await mainWin.loadURL(`${baseUrl}/index.html`);

  if (sessionTestMode === '1' || sessionTestMode === '2') {
    const outShot = process.env.ERT_SMOKE_SHOT || path.join(__dirname, `session-launch${sessionTestMode}.png`);
    const stateFile = process.env.ERT_SESSION_STATE;
    await waitForCondition(
      mainWin.webContents,
      "document.getElementById('splashActions') && getComputedStyle(document.getElementById('splashActions')).display !== 'none'",
      90000
    );

    if (sessionTestMode === '1') {
      await mainWin.webContents.executeJavaScript("enterApp('new_gps')");
      await new Promise(r => setTimeout(r, 1000));
      const state = await mainWin.webContents.executeJavaScript(`
        (() => {
          S.scanIdx = 7;
          S.unsaved = true;
          saveLastSession();
          return { n: S.readings.length, i: S.scanIdx, count: S.count };
        })()
      `);
      if (!(state && state.n > 7 && state.i >= 7)) {
        throw new Error(`Launch 1 survey scan state invalid: ${JSON.stringify(state)}`);
      }
      if (stateFile) {
        fs.writeFileSync(stateFile, JSON.stringify(state, null, 2));
      }
      await new Promise(r => setTimeout(r, 500));
    } else {
      await mainWin.webContents.executeJavaScript("enterApp('resume')");
      await new Promise(r => setTimeout(r, 1000));
      const restored = await mainWin.webContents.executeJavaScript(`
        ({ n: S.readings.length, i: S.scanIdx, count: S.count })
      `);
      if (!(restored && restored.n > 7 && restored.i >= 7)) {
        throw new Error(`Launch 2 session did not restore: ${JSON.stringify(restored)}`);
      }
      if (stateFile && fs.existsSync(stateFile)) {
        const prev = JSON.parse(fs.readFileSync(stateFile, 'utf8'));
        if (restored.n !== prev.n || restored.i !== prev.i || restored.count !== prev.count) {
          throw new Error(`Launch 2 state mismatch: expected ${JSON.stringify(prev)}, got ${JSON.stringify(restored)}`);
        }
      }
    }

    const pageErrors = await mainWin.webContents.executeJavaScript('window.__ertTestErrors || []');
    const allErrors = [...errors, ...pageErrors];
    const img = await mainWin.webContents.capturePage();
    fs.writeFileSync(outShot, img.toPNG());
    if (allErrors.length > 0) {
      throw new Error(`Page/console errors detected: ${allErrors.slice(0, 5).join(' | ')}`);
    }
    app.quit();
    return;
  }

  if (process.env.ERT_SMOKE_TEST === '1') {
    const outShot = process.env.ERT_SMOKE_SHOT || path.join(__dirname, 'smoke-windows.png');
    await mainWin.webContents.executeJavaScript('new Promise(r => setTimeout(r, 1500))');
    const img = await mainWin.webContents.capturePage();
    fs.writeFileSync(outShot, img.toPNG());
    app.quit();
  }
}

// Single-instance lock so Windows boot never spawns duplicate consoles
if (!isTestRun) {
  const gotLock = app.requestSingleInstanceLock();
  if (!gotLock) {
    app.quit();
  } else {
    app.on('second-instance', () => {
      if (mainWin) {
        if (mainWin.isMinimized()) mainWin.restore();
        mainWin.focus();
      }
    });
  }
}

app.whenReady().then(() => createWindow().catch((err) => {
  console.error(err);
  process.exitCode = 1;
  app.quit();
}));

app.on('will-quit', () => {
  try { globalShortcut.unregisterAll(); } catch (_) {}
});

app.on('window-all-closed', () => {
  if (staticSrv) staticSrv.close();
  app.quit();
});

ipcMain.on('ert-quit-app', () => {
  try { if (staticSrv) staticSrv.close(); } catch (_) {}
  app.quit();
});

ipcMain.handle('ert-get-config', () => ({ ...desktopCfg }));

ipcMain.handle('ert-get-status', () => ({
  platform: process.platform,
  isPackaged: app.isPackaged,
  version: app.getVersion(),
  kioskMode: !!desktopCfg.kioskMode,
  autoStart: !!desktopCfg.autoStart,
  alwaysOnTop: !!desktopCfg.alwaysOnTop,
  escapeShortcut: 'Ctrl+Shift+Alt+X'
}));

ipcMain.handle('ert-set-config', (_event, patch) => {
  if (patch && typeof patch === 'object') {
    if (typeof patch.kioskMode === 'boolean') desktopCfg.kioskMode = patch.kioskMode;
    if (typeof patch.autoStart === 'boolean') desktopCfg.autoStart = patch.autoStart;
    if (typeof patch.alwaysOnTop === 'boolean') desktopCfg.alwaysOnTop = patch.alwaysOnTop;
  }
  saveDesktopConfig(desktopCfg);
  applyAutoStart(desktopCfg);
  applyWindowKiosk(mainWin, desktopCfg);
  return { ok: true, config: { ...desktopCfg } };
});

ipcMain.handle('ert-power', async (_event, action) => {
  const act = String(action || '').toLowerCase();
  if (act === 'restart') {
    try { if (staticSrv) staticSrv.close(); } catch (_) {}
    app.relaunch({ args: desktopCfg.kioskMode ? ['--kiosk'] : [] });
    app.exit(0);
    return { ok: true, action: act };
  }
  if (act === 'quit') {
    try { if (staticSrv) staticSrv.close(); } catch (_) {}
    app.quit();
    return { ok: true, action: act };
  }
  if (act === 'exit_kiosk') {
    desktopCfg.kioskMode = false;
    desktopCfg.alwaysOnTop = false;
    saveDesktopConfig(desktopCfg);
    applyAutoStart(desktopCfg);
    applyWindowKiosk(mainWin, desktopCfg);
    if (process.platform === 'win32') {
      return await runWinCmd('explorer.exe', []);
    }
    return { ok: true, action: act };
  }
  if (process.platform !== 'win32') {
    return { ok: false, unsupported: true, platform: process.platform, error: 'OS power commands require Windows.' };
  }
  if (act === 'shutdown') {
    return await runWinCmd('shutdown', ['/s', '/t', '0']);
  }
  if (act === 'restart_pc') {
    return await runWinCmd('shutdown', ['/r', '/t', '0']);
  }
  if (act === 'sleep') {
    return await runWinCmd('rundll32.exe', ['powrprof.dll,SetSuspendState', '0,1,0']);
  }
  if (act === 'lock') {
    return await runWinCmd('rundll32.exe', ['user32.dll,LockWorkStation']);
  }
  return { ok: false, error: `Unknown power action: ${act}` };
});

ipcMain.handle('ert-get-location', async () => {
  if (process.platform !== 'win32') {
    return { ok: false, error: 'Native location requires Windows.' };
  }
  const psScript = [
    "Add-Type -AssemblyName System.Device;",
    "$w = New-Object System.Device.Location.GeoCoordinateWatcher;",
    "$w.Start();",
    "$tries = 0;",
    "while (($w.Status -ne 'Ready' -or $w.Position.Location.IsUnknown) -and $tries -lt 40) { Start-Sleep -Milliseconds 250; $tries++; }",
    "$loc = $w.Position.Location;",
    "$w.Stop();",
    "if ($loc.IsUnknown) { Write-Output 'UNKNOWN' } else { Write-Output (@{ lat=$loc.Latitude; lon=$loc.Longitude; acc=$loc.HorizontalAccuracy; alt=$loc.Altitude } | ConvertTo-Json -Compress) }"
  ].join(' ');
  return new Promise((resolve) => {
    const child = require('node:child_process').execFile(
      'powershell.exe',
      ['-NoProfile', '-NonInteractive', '-Command', psScript],
      { timeout: 13000, windowsHide: true },
      (err, stdout) => {
        if (err) return resolve({ ok: false, error: err.message });
        const out = String(stdout || '').trim();
        if (!out || out === 'UNKNOWN') return resolve({ ok: false, error: 'Location unavailable from Windows Location Service.' });
        try {
          const d = JSON.parse(out);
          if (typeof d.lat !== 'number' || typeof d.lon !== 'number') return resolve({ ok: false, error: 'Invalid coordinates.' });
          resolve({
            ok: true,
            coords: {
              latitude: d.lat,
              longitude: d.lon,
              accuracy: Number.isFinite(d.acc) && d.acc > 0 ? d.acc : 50,
              altitude: Number.isFinite(d.alt) ? d.alt : null,
              heading: null,
              speed: null
            },
            timestamp: Date.now()
          });
        } catch (e) {
          resolve({ ok: false, error: e.message });
        }
      }
    );
    child.on('error', (e) => resolve({ ok: false, error: e.message }));
  });
});
