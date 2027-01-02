const { app, BrowserWindow, shell, session, dialog, ipcMain, globalShortcut } = require('electron');
const cp = require('node:child_process') || {};
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');

const ALLOWED_PERMS = new Set(['serial', 'usb', 'hid', 'bluetooth', 'geolocation', 'clipboard-sanitized-write']);
const ALLOWED_DEVS = new Set(['serial', 'usb', 'hid', 'bluetooth']);

function portPriority(p) {
  const s = `${(p && p.displayName) || ''} ${(p && p.portName) || ''}`.toLowerCase();
  if (/ch340|ch341|cp210|ftdi|ft232|stm32|esp32|arduino|silicon labs|wch|usb[- ]?serial|usb[- ]?uart/.test(s)) return 0;
  if (/bluetooth|intel.*sol|standard serial|modem|virtual/.test(s)) return 2;
  return 1;
}

function sortSerialPorts(portList) {
  if (!Array.isArray(portList)) return [];
  return [...portList].sort((a, b) => portPriority(a) - portPriority(b));
}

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

function startStaticServer() {
  return new Promise((resolve, reject) => {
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

if (process.env.ERT_USER_DATA) {
  app.setPath('userData', process.env.ERT_USER_DATA);
}

let mainWin = null;
let staticSrv = null;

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
  staticSrv = await startStaticServer();
  const { port } = staticSrv.address();
  const baseUrl = `http://127.0.0.1:${port}`;
  const appOrigin = new URL(baseUrl).origin;
  function isAppUrl(raw) {
    if (!URL.canParse(raw)) return false;
    const url = new URL(raw);
    return url.protocol === 'http:' && url.origin === appOrigin;
  }
  function openExternal(raw) {
    if (!URL.canParse(raw)) return;
    const url = new URL(raw);
    if (['https:', 'http:', 'mailto:', 'tel:'].includes(url.protocol)) {
      shell.openExternal(url.href).catch(err => console.warn('External link failed', err.message));
    }
  }
  const sessionTestMode = process.env.ERT_SESSION_TEST;
  const errors = [];

  if (sessionTestMode && port !== 43127) {
    throw new Error(`Expected fixed port 43127 for session test, got ${port}`);
  }

  const ses = session.defaultSession;
  const isTestRun = process.env.ERT_SESSION_TEST === '1' || process.env.ERT_SESSION_TEST === '2' || process.env.ERT_SMOKE_TEST === '1';
  ses.setPermissionCheckHandler((wc, permission, requestingOrigin, details) => {
    const src = requestingOrigin || (details && details.requestingUrl) || (wc && typeof wc.getURL === 'function' ? wc.getURL() : '');
    return isAppUrl(src) && ALLOWED_PERMS.has(permission);
  });
  if (typeof ses.setPermissionRequestHandler === 'function') {
    ses.setPermissionRequestHandler((wc, permission, callback, details) => {
      const src = (details && details.requestingUrl) || (wc && typeof wc.getURL === 'function' ? wc.getURL() : '');
      callback(isAppUrl(src) && ALLOWED_PERMS.has(permission));
    });
  }
  ses.setDevicePermissionHandler((details) => {
    const src = (details && (details.origin || details.requestingUrl)) || '';
    return isAppUrl(src) && ALLOWED_DEVS.has(details.deviceType);
  });
  ses.on('select-serial-port', (event, portList, wc, callback) => {
    event.preventDefault();
    const src = wc && typeof wc.getURL === 'function' ? wc.getURL() : '';
    if (!isAppUrl(src)) {
      callback('');
      return;
    }
    const sorted = sortSerialPorts(portList);
    if (!sorted.length) {
      callback('');
      return;
    }
    if (isTestRun || !dialog || typeof dialog.showMessageBox !== 'function') {
      callback(sorted[0].portId);
      return;
    }
    const labels = sorted.map((p) => `${p.portName || 'COM?'} — ${p.displayName || 'Serial Device'}`);
    const cancelIdx = labels.length;
    dialog.showMessageBox(mainWin, {
      type: 'question',
      title: 'اختر منفذ الميكروكنترولر / Select COM Port',
      message: 'تم العثور على منافذ تسلسلية. اختر المنفذ المتصل بالجهاز (USB-UART أولًا):',
      detail: 'نصيحة: اختر CH340 / CP210x / FTDI / STM32 / ESP32 وتجنّب منافذ Bluetooth الوهمية.',
      buttons: [...labels, 'إلغاء / Cancel'],
      defaultId: 0,
      cancelId: cancelIdx,
      noLink: true
    }).then((res) => {
      const idx = res && typeof res.response === 'number' ? res.response : cancelIdx;
      callback(idx >= 0 && idx < sorted.length ? sorted[idx].portId : '');
    }).catch(() => callback(''));
  });

  mainWin = new BrowserWindow({
    width: 1366,
    height: 768,
    minWidth: 1280,
    minHeight: 720,
    title: 'ERT OS 4000',
    icon: path.join(__dirname, 'icon.png'),
    webPreferences: {
      contextIsolation: true,
      sandbox: true,
      nodeIntegration: false,
      preload: path.join(__dirname, 'preload.js')
    }
  });

  mainWin.webContents.on('console-message', (_event, level, message) => {
    if (level === 3 && !/Failed to load resource|TypeError: Failed to fetch|Offline tile unavailable/.test(message)) {
      errors.push(`console.error: ${message}`);
    }
  });
  mainWin.webContents.on('render-process-gone', (_event, details) => {
    errors.push(`render-process-gone: ${details.reason}`);
  });
  mainWin.webContents.on('did-fail-load', (_event, errorCode, errorDescription, validatedURL) => {
    if (errorCode !== -3 && validatedURL && isAppUrl(validatedURL)) {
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
    if (isAppUrl(url)) return { action: 'allow' };
    openExternal(url);
    return { action: 'deny' };
  });

  mainWin.webContents.on('will-navigate', (event, url) => {
    if (!isAppUrl(url)) {
      event.preventDefault();
      openExternal(url);
    }
  });

  let allowClose = false;
  async function saveBeforeQuit() {
    if (!mainWin || (typeof mainWin.isDestroyed === 'function' && mainWin.isDestroyed())) return;
    if (!mainWin.webContents || typeof mainWin.webContents.executeJavaScript !== 'function') return;
    const call = mainWin.webContents.executeJavaScript(
      "(() => { try { if (typeof saveLastSession === 'function') { saveLastSession(); return true; } } catch (_) {} return false; })()"
    ).catch(() => false);
    const guard = new Promise(r => setTimeout(() => r(false), 1500));
    await Promise.race([call, guard]);
  }

  if (!isTestRun && typeof mainWin.on === 'function') {
    mainWin.on('close', (event) => {
      if (allowClose) return;
      if (event && typeof event.preventDefault === 'function') event.preventDefault();
      allowClose = true;
      saveBeforeQuit().finally(() => {
        if (mainWin && (!mainWin.isDestroyed || !mainWin.isDestroyed()) && typeof mainWin.close === 'function') {
          mainWin.close();
        }
      });
    });
  }

  if (!isTestRun && mainWin.webContents && typeof mainWin.webContents.on === 'function') {
    mainWin.webContents.on('before-input-event', (event, input) => {
      if (!input || input.type !== 'keyDown') return;
      if (input.key === 'F11' && typeof mainWin.setFullScreen === 'function') {
        event.preventDefault();
        mainWin.setFullScreen(!mainWin.isFullScreen());
        return;
      }
      if (input.key === 'Escape' && ((mainWin.isFullScreen && mainWin.isFullScreen()) || (mainWin.isKiosk && mainWin.isKiosk()))) {
        mainWin.webContents.executeJavaScript(
          "!!document.querySelector('#modalBg.open,#oskPanel.show,#aiSearchModal.show,#sndPanel:not([hidden])')"
        ).then((hasModal) => {
          if (!hasModal && mainWin && (!mainWin.isDestroyed || !mainWin.isDestroyed())) {
            if (mainWin.isKiosk && mainWin.isKiosk()) mainWin.setKiosk(false);
            if (mainWin.isFullScreen && mainWin.isFullScreen()) mainWin.setFullScreen(false);
          }
        }).catch(() => {});
      }
    });
  }

  const DEFAULT_CFG = { kioskMode: false, autoStart: false, alwaysOnTop: false };
  const cfgFile = () => path.join(typeof app.getPath === 'function' ? app.getPath('userData') : __dirname, 'ert-desktop-config.json');
  const loadCfg = () => {
    try {
      if (typeof fs.existsSync === 'function' && fs.existsSync(cfgFile())) {
        const raw = JSON.parse(fs.readFileSync(cfgFile(), 'utf8'));
        return {
          kioskMode: Boolean(raw && raw.kioskMode),
          autoStart: Boolean(raw && raw.autoStart),
          alwaysOnTop: Boolean(raw && raw.alwaysOnTop)
        };
      }
    } catch (_) {}
    return { ...DEFAULT_CFG };
  };
  const saveCfg = (c) => {
    try {
      if (typeof fs.mkdirSync === 'function') fs.mkdirSync(path.dirname(cfgFile()), { recursive: true });
      if (typeof fs.writeFileSync === 'function') fs.writeFileSync(cfgFile(), JSON.stringify(c, null, 2), 'utf8');
    } catch (_) {}
  };
  const desktopCfg = loadCfg();
  if (Array.isArray(process.argv) && process.argv.includes('--kiosk')) desktopCfg.kioskMode = true;
  const applyAutoStart = (c) => {
    if (isTestRun || typeof app.setLoginItemSettings !== 'function') return;
    if (process.platform === 'win32' || process.platform === 'darwin') {
      try {
        app.setLoginItemSettings({
          openAtLogin: !!c.autoStart,
          path: process.execPath,
          args: c.kioskMode ? ['--kiosk'] : []
        });
      } catch (_) {}
    }
  };
  const applyKiosk = (c) => {
    if (isTestRun || !mainWin || (mainWin.isDestroyed && mainWin.isDestroyed())) return;
    const k = !!c.kioskMode;
    try {
      if (typeof mainWin.setAlwaysOnTop === 'function') mainWin.setAlwaysOnTop(k || !!c.alwaysOnTop);
      if (typeof mainWin.setKiosk === 'function') mainWin.setKiosk(k);
      if (typeof mainWin.setFullScreen === 'function') mainWin.setFullScreen(k);
      if (typeof mainWin.setMenuBarVisibility === 'function') mainWin.setMenuBarVisibility(!k);
    } catch (_) {}
  };
  applyAutoStart(desktopCfg);
  if (desktopCfg.kioskMode) applyKiosk(desktopCfg);

  if (!isTestRun && globalShortcut && typeof globalShortcut.register === 'function') {
    try {
      globalShortcut.register('CommandOrControl+Shift+Alt+X', () => {
        desktopCfg.kioskMode = false;
        desktopCfg.alwaysOnTop = false;
        saveCfg(desktopCfg);
        applyAutoStart(desktopCfg);
        applyKiosk(desktopCfg);
      });
    } catch (_) {}
  }
  if (typeof app.on === 'function') {
    app.on('will-quit', () => {
      try { if (globalShortcut && typeof globalShortcut.unregisterAll === 'function') globalShortcut.unregisterAll(); } catch (_) {}
    });
  }

  if (ipcMain && typeof ipcMain.handle === 'function') {
    const senderAllowed = (event) => {
      const url = (event && event.senderFrame && event.senderFrame.url) || (event && event.sender && typeof event.sender.getURL === 'function' ? event.sender.getURL() : '');
      return isAppUrl(url);
    };
    ipcMain.removeHandler?.('ert-get-config');
    ipcMain.handle('ert-get-config', async (event) => {
      if (!senderAllowed(event)) return { ok: false, error: 'Denied: non-app origin.' };
      return { ok: true, config: { ...desktopCfg } };
    });
    ipcMain.removeHandler?.('ert-set-config');
    ipcMain.handle('ert-set-config', async (event, patch) => {
      if (!senderAllowed(event)) return { ok: false, error: 'Denied: non-app origin.' };
      if (patch && typeof patch === 'object') {
        if (typeof patch.kioskMode === 'boolean') desktopCfg.kioskMode = patch.kioskMode;
        if (typeof patch.autoStart === 'boolean') desktopCfg.autoStart = patch.autoStart;
        if (typeof patch.alwaysOnTop === 'boolean') desktopCfg.alwaysOnTop = patch.alwaysOnTop;
      }
      saveCfg(desktopCfg);
      applyAutoStart(desktopCfg);
      applyKiosk(desktopCfg);
      return { ok: true, config: { ...desktopCfg } };
    });
    ipcMain.removeHandler?.('ert-get-status');
    ipcMain.handle('ert-get-status', async (event) => {
      if (!senderAllowed(event)) return { ok: false, error: 'Denied: non-app origin.' };
      return {
        ok: true,
        platform: process.platform,
        isPackaged: Boolean(app.isPackaged),
        version: typeof app.getVersion === 'function' ? app.getVersion() : '0.0.0',
        kioskMode: !!desktopCfg.kioskMode,
        autoStart: !!desktopCfg.autoStart,
        alwaysOnTop: !!desktopCfg.alwaysOnTop,
        escapeShortcut: 'Ctrl+Shift+Alt+X'
      };
    });
    ipcMain.removeHandler?.('ert-power');
    ipcMain.handle('ert-power', async (event, action) => {
      if (!senderAllowed(event)) return { ok: false, error: 'Denied: non-app origin.' };
      const act = String(action || '').toLowerCase();
      const POWER_LABELS = {
        shutdown: 'إيقاف تشغيل الجهاز (Shut Down)',
        restart_pc: 'إعادة تشغيل الجهاز (Restart PC)',
        sleep: 'وضع السكون (Sleep)',
        lock: 'قفل الشاشة (Lock)',
        restart: 'إعادة تشغيل البرنامج (Restart App)',
        quit: 'إغلاق البرنامج (Quit)',
        exit_kiosk: 'الخروج من وضع Kiosk'
      };
      if (!Object.prototype.hasOwnProperty.call(POWER_LABELS, act)) {
        return { ok: false, error: `Unknown power action: ${act}` };
      }
      if (act === 'exit_kiosk') {
        desktopCfg.kioskMode = false;
        desktopCfg.alwaysOnTop = false;
        saveCfg(desktopCfg);
        applyAutoStart(desktopCfg);
        applyKiosk(desktopCfg);
        return { ok: true, action: act };
      }
      // Block OS power/quit actions while a scan is active or work is unsaved
      let guard = { scanning: false, unsaved: false };
      if (mainWin && mainWin.webContents && typeof mainWin.webContents.executeJavaScript === 'function') {
        try {
          const st = await mainWin.webContents.executeJavaScript(
            '({ scanning: Boolean(window.S && S.scanning), unsaved: Boolean(window.S && S.unsaved) })'
          );
          if (st && typeof st === 'object') guard = { scanning: Boolean(st.scanning), unsaved: Boolean(st.unsaved) };
        } catch (_) {}
      }
      if (guard.scanning || guard.unsaved) {
        return { ok: false, blocked: true, reason: guard.scanning ? 'scan_active' : 'unsaved_work' };
      }
      if (!dialog || typeof dialog.showMessageBox !== 'function') {
        return { ok: false, error: 'Confirmation dialog unavailable.' };
      }
      const res = await dialog.showMessageBox(mainWin, {
        type: 'warning',
        title: 'تأكيد إجراء الطاقة / Confirm Power Action',
        message: `هل تريد تنفيذ: ${POWER_LABELS[act]}؟`,
        buttons: ['إلغاء / Cancel', 'تأكيد / Confirm'],
        defaultId: 0,
        cancelId: 0,
        noLink: true
      });
      if (!res || res.response !== 1) {
        return { ok: false, cancelled: true, action: act };
      }
      if (act === 'quit') {
        await saveBeforeQuit();
        allowClose = true;
        try { if (staticSrv) staticSrv.close(); } catch (_) {}
        if (typeof app.quit === 'function') app.quit();
        return { ok: true, action: act };
      }
      if (act === 'restart') {
        await saveBeforeQuit();
        allowClose = true;
        try { if (staticSrv) staticSrv.close(); } catch (_) {}
        if (typeof app.relaunch === 'function') app.relaunch({ args: desktopCfg.kioskMode ? ['--kiosk'] : [] });
        if (typeof app.exit === 'function') app.exit(0);
        return { ok: true, action: act };
      }
      if (process.platform !== 'win32') {
        return { ok: false, unsupported: true, platform: process.platform, error: 'OS power commands require Windows.' };
      }
      const runCmd = (cmd, args) => new Promise((resolve) => {
        if (typeof cp.execFile !== 'function') return resolve({ ok: false, error: 'execFile unavailable.' });
        try {
          cp.execFile(cmd, args, { windowsHide: true }, (err) => {
            if (err) resolve({ ok: false, action: act, error: err.message });
            else resolve({ ok: true, action: act, cmd, args });
          });
        } catch (e) {
          resolve({ ok: false, action: act, error: String((e && e.message) || e) });
        }
      });
      if (act === 'shutdown') return await runCmd('shutdown', ['/s', '/t', '0']);
      if (act === 'restart_pc') return await runCmd('shutdown', ['/r', '/t', '0']);
      if (act === 'sleep') return await runCmd('rundll32.exe', ['powrprof.dll,SetSuspendState', '0,1,0']);
      if (act === 'lock') return await runCmd('rundll32.exe', ['user32.dll,LockWorkStation']);
      return { ok: false, error: `Unknown power action: ${act}` };
    });
    ipcMain.removeHandler?.('ert-quit-app');
    ipcMain.handle('ert-quit-app', async (event) => {
      if (!senderAllowed(event)) return { ok: false, error: 'Denied: non-app origin.' };
      await saveBeforeQuit();
      allowClose = true;
      try { if (staticSrv) staticSrv.close(); } catch (_) {}
      if (typeof app.quit === 'function') app.quit();
      return { ok: true };
    });
    ipcMain.removeHandler?.('ert-get-location');
    ipcMain.handle('ert-get-location', async (event, opts) => {
      if (!senderAllowed(event)) {
        return { ok: false, source: 'windows-location-service', error: 'Denied: non-app origin.' };
      }
      if (!opts || opts.userInitiated !== true) {
        return { ok: false, source: 'windows-location-service', error: 'User action required before requesting location.' };
      }
      if (process.platform !== 'win32') {
        return { ok: false, unsupported: true, source: 'windows-location-service', error: 'Native location requires Windows.' };
      }
      if (typeof cp.execFile !== 'function') {
        return { ok: false, source: 'windows-location-service', error: 'execFile unavailable.' };
      }
      const psScript = [
        'Add-Type -AssemblyName System.Device;',
        '$w = New-Object System.Device.Location.GeoCoordinateWatcher;',
        '$w.Start();',
        '$tries = 0;',
        "while (($w.Status -ne 'Ready' -or $w.Position.Location.IsUnknown) -and $tries -lt 40) { Start-Sleep -Milliseconds 250; $tries++; }",
        '$loc = $w.Position.Location;',
        '$w.Stop();',
        "if ($loc.IsUnknown) { Write-Output 'UNKNOWN' } else { Write-Output (@{ lat=$loc.Latitude; lon=$loc.Longitude; acc=$loc.HorizontalAccuracy; alt=$loc.Altitude } | ConvertTo-Json -Compress) }"
      ].join(' ');
      return new Promise((resolve) => {
        const child = cp.execFile(
          'powershell.exe',
          ['-NoProfile', '-NonInteractive', '-Command', psScript],
          { timeout: 13000, windowsHide: true },
          (err, stdout) => {
            if (err) return resolve({ ok: false, source: 'windows-location-service', error: err.message });
            const out = String(stdout || '').trim();
            if (!out || out === 'UNKNOWN') {
              return resolve({ ok: false, source: 'windows-location-service', error: 'Location unavailable from Windows Location Service.' });
            }
            try {
              const d = JSON.parse(out);
              if (typeof d.lat !== 'number' || typeof d.lon !== 'number') {
                return resolve({ ok: false, source: 'windows-location-service', error: 'Invalid coordinates.' });
              }
              resolve({
                ok: true,
                source: 'windows-location-service',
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
              resolve({ ok: false, source: 'windows-location-service', error: e.message });
            }
          }
        );
        if (child && typeof child.on === 'function') {
          child.on('error', (e) => resolve({ ok: false, source: 'windows-location-service', error: e.message }));
        }
      });
    });
  }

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

const isTestEnv = process.env.ERT_SESSION_TEST === '1' || process.env.ERT_SESSION_TEST === '2' || process.env.ERT_SMOKE_TEST === '1';
let singleLockOk = true;
if (!isTestEnv && typeof app.requestSingleInstanceLock === 'function') {
  singleLockOk = app.requestSingleInstanceLock();
  if (!singleLockOk) {
    if (typeof app.quit === 'function') app.quit();
  } else {
    app.on('second-instance', () => {
      if (mainWin && (!mainWin.isDestroyed || !mainWin.isDestroyed())) {
        if (typeof mainWin.isMinimized === 'function' && mainWin.isMinimized()) mainWin.restore();
        if (typeof mainWin.focus === 'function') mainWin.focus();
      }
    });
  }
}

if (singleLockOk) {
  app.whenReady().then(() => createWindow().catch((err) => {
    console.error(err);
    process.exitCode = 1;
    app.quit();
  }));
}
app.on('window-all-closed', () => {
  if (staticSrv) staticSrv.close();
  app.quit();
});
