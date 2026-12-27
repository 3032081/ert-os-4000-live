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

let mainWin = null;
let staticSrv = null;

async function createWindow() {
  staticSrv = await startStaticServer();
  const { port } = staticSrv.address();
  const baseUrl = `http://127.0.0.1:${port}`;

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
    webPreferences: {
      contextIsolation: true,
      sandbox: true,
      nodeIntegration: false,
      preload: path.join(__dirname, 'preload.js')
    }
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

  if (process.env.ERT_SMOKE_TEST === '1') {
    const outShot = process.env.ERT_SMOKE_SHOT || path.join(__dirname, 'smoke-windows.png');
    await mainWin.webContents.executeJavaScript('new Promise(r => setTimeout(r, 1500))');
    const img = await mainWin.webContents.capturePage();
    fs.writeFileSync(outShot, img.toPNG());
    app.quit();
  }
}

app.whenReady().then(createWindow);
app.on('window-all-closed', () => {
  if (staticSrv) staticSrv.close();
  app.quit();
});
