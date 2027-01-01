const { app, BrowserWindow, shell, session } = require('electron');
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
  function isLocal(url) {
    try {
      const target = new URL(url);
      return target.protocol === 'http:' && target.origin === baseUrl && !target.username && !target.password;
    } catch { return false; }
  }

  function openExternal(url) {
    let target;
    try { target = new URL(url); } catch { return; }
    if (target.username || target.password || !['https:', 'http:', 'mailto:'].includes(target.protocol)) return;
    shell.openExternal(target.href).catch(() => console.warn('Cannot open external link'));
  }

  const sessionTestMode = process.env.ERT_SESSION_TEST;
  const errors = [];

  if (sessionTestMode && port !== 43127) {
    throw new Error(`Expected fixed port 43127 for session test, got ${port}`);
  }

  const ses = session.defaultSession;
  ses.setPermissionCheckHandler((_wc, permission) => permission === 'serial');
  ses.setDevicePermissionHandler((details) => details.deviceType === 'serial');
  ses.on('select-serial-port', (event, portList, _wc, callback) => {
    event.preventDefault();
    callback(portList && portList.length ? portList[0].portId : '');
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
    if (errorCode !== -3 && validatedURL && isLocal(validatedURL)) {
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
    if (isLocal(url)) return { action: 'allow' };
    openExternal(url);
    return { action: 'deny' };
  });

  mainWin.webContents.on('will-redirect', (event, url) => {
    if (!isLocal(url)) event.preventDefault();
  });

  mainWin.webContents.on('will-navigate', (event, url) => {
    if (!isLocal(url)) {
      event.preventDefault();
      openExternal(url);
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

app.whenReady().then(() => createWindow().catch((err) => {
  console.error(err);
  process.exitCode = 1;
  app.quit();
}));
app.on('window-all-closed', () => {
  if (staticSrv) staticSrv.close();
  app.quit();
});
