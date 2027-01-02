const APP_CACHE = 'ert-os-4000-app-v80';
const ASSET_CACHE = 'ert-os-4000-assets-v2';
const TILE_CACHE = 'ert-os-4000-tiles-v1';
const MAX_TILES = 1600;

const CORE_URLS = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icon.svg',
  './manuals/icons3d.js',
  './manuals/help-bubbles.js',
  './manuals/lang-more.js',
  './manuals/book-operation.js',
  './manuals/book-academic-arrays.js',
  './manuals/book-software-catalogs.js',
  './manuals/book-maintenance-hardware.js',
  './manuals/book-references.js',
  './manuals/book-originals.js',
  './manuals/book-diagrams.js',
  './manuals/book-external-catalogs-pro.js',
  './manuals/book-university-atlas-labs.js',
  './manuals/book-world-classics.js'
];

const VENDOR_URLS = [
  './vendor/maplibre-gl-4.7.1/maplibre-gl.css',
  './vendor/maplibre-gl-4.7.1/maplibre-gl.js',
  './vendor/qrcode-generator-2.0.4/qrcode.js'
];

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const appCache = await caches.open(APP_CACHE);
    await appCache.addAll(CORE_URLS);
    const assetCache = await caches.open(ASSET_CACHE);
    await assetCache.addAll(VENDOR_URLS);
    self.skipWaiting();
  })());
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const keep = new Set([APP_CACHE, ASSET_CACHE, TILE_CACHE]);
    const keys = await caches.keys();
    await Promise.all(keys.filter(k => k.startsWith('ert-os-4000-') && !keep.has(k)).map(k => caches.delete(k)));
    await self.clients.claim();
  })());
});

async function trimTileCache() {
  try {
    const cache = await caches.open(TILE_CACHE);
    const keys = await cache.keys();
    if (keys.length > MAX_TILES) {
      const delCount = keys.length - MAX_TILES;
      for (let i = 0; i < delCount; i++) await cache.delete(keys[i]);
    }
  } catch (_) {}
}

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  // 1. Google / Map tiles: Cache-first + background refresh for instant offline desert/field maps
  if (url.hostname.includes('google.com') && url.pathname.includes('/vt')) {
    event.respondWith((async () => {
      const cache = await caches.open(TILE_CACHE);
      const cached = await cache.match(req);
      if (cached) {
        fetch(req).then(res => { if (res && res.ok) cache.put(req, res.clone()); }).catch(() => {});
        return cached;
      }
      try {
        const res = await fetch(req);
        if (res && (res.ok || res.type === 'opaque')) {
          cache.put(req, res.clone());
          trimTileCache();
        }
        return res;
      } catch (_) {
        return new Response('', { status: 504, statusText: 'Offline tile unavailable' });
      }
    })());
    return;
  }

  // 2. Libraries in vendor/ (the version is in the folder name) and fonts: Cache-first
  if ((url.origin === self.location.origin && url.pathname.includes('/vendor/')) || url.hostname.includes('unpkg.com') || url.hostname.includes('fonts.googleapis.com') || url.hostname.includes('fonts.gstatic.com')) {
    event.respondWith((async () => {
      const cache = await caches.open(ASSET_CACHE);
      const cached = await cache.match(req, { ignoreVary: true });
      if (cached) return cached;
      try {
        const res = await fetch(req);
        if (res && res.ok) cache.put(req, res.clone());
        return res;
      } catch (_) {
        return cached || new Response('', { status: 504 });
      }
    })());
    return;
  }

  // 3. App Shell (same-origin): Network-first with instant offline cache fallback
  if (url.origin === self.location.origin) {
    event.respondWith((async () => {
      const cache = await caches.open(APP_CACHE);
      const saved = async () => (await cache.match(req)) || (req.mode === 'navigate' ? cache.match('./index.html') : undefined);
      try {
        const res = await fetch(req);
        if (res && res.ok) cache.put(req, res.clone());
        if (res.status >= 500) return (await saved()) || res; // the server is down: the saved copy opens, as without a network
        return res;
      } catch (_) {
        return (await saved()) || new Response('', { status: 504 });
      }
    })());
  }
});

self.addEventListener('message', async event => {
  if (event.data && event.data.type === 'CLEAR_TILES') {
    await caches.delete(TILE_CACHE);
    event.ports[0]?.postMessage({ ok: true });
  } else if (event.data && event.data.type === 'TILE_STATS') {
    const cache = await caches.open(TILE_CACHE);
    const keys = await cache.keys();
    event.ports[0]?.postMessage({ count: keys.length });
  }
});
