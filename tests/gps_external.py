# External GPS receivers in the Communications page, with a port that plays the receiver (no real receiver was tried)
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(name, good, info=''):
    print('ok  ' if good else 'FAIL', name, '' if good else info)
    if not good: bad.append(name)
FAKE = """() => { const enc = new TextEncoder(); window.nm = b => { let c = 0; for(const ch of b) c ^= ch.charCodeAt(0); return '$' + b + '*' + c.toString(16).toUpperCase().padStart(2, '0') + '\\r\\n'; };
  window.FP = { opened:[], sent:0, right:115200, getInfo:() => ({ usbVendorId:5446, usbProductId:425 }), async open(o){ this.opened.push(o.baudRate); this.baud = o.baudRate; this.readable = new ReadableStream({ start:c => { this.c = c; } }); this.t = setInterval(() => { try{ this.c.enqueue(this.baud === this.right ? enc.encode(FP.say()) : new Uint8Array([200, 13, 10, 7, 36, 90])); }catch(_){} }, 60); }, async close(){ clearInterval(this.t); this.closed = true; }, get writable(){ this.sent++; return null; } };
  FP.say = () => nm('GNGGA,101112.00,3002.6400,N,03114.1400,E,4,18,0.7,74.5,M,15.0,M,1.0,0001') + nm('GNGST,101112.00,,,,,0.012,0.016,0.03');
  Object.defineProperty(navigator, 'serial', { configurable:true, value:{ requestPort:async () => FP, getPorts:async () => [FP], addEventListener(){} } }); }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); errs = []
    p.on('pageerror', lambda e: errs.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    p.evaluate("enterApp('new_gps')"); p.wait_for_function('_entered'); p.evaluate(FAKE); p.evaluate("HELP.set({on:false}); setLanguage('ar')"); p.wait_for_timeout(500)
    p.evaluate("connectSerialNmeaGps()"); p.wait_for_timeout(600); ok('the old button opens the card in Communications', p.is_visible('#gpsExtCard'))
    line = p.evaluate('[S.startLat, S.startLon]'); p.click("#gpsExtCard button[onclick='GPS_EXT.connect()']"); p.wait_for_function('GPS_EXT.live()', timeout=15000); i = p.evaluate('GPS_EXT.info()')
    ok('found the speed by itself', i['baud'] == 115200, i['baud']); ok('position', abs(i['lat'] - 30.044) < 1e-6 and abs(i['lon'] - 31.2356667) < 1e-6, i)
    ok("the receiver's own error (2 cm)", abs(p.evaluate('S.gpsAcc') - .02) < .001); ok('the line did not move', p.evaluate('[S.startLat, S.startLon]') == line); ok('nothing is sent to the receiver', p.evaluate('FP.sent') == 0)
    t = p.inner_text('#gpsExtCard'); ok('state on the card', 'RTK ثابت' in t and '18' in t and '30.0440000' in t, t[:300])
    ok('the computer position does not replace it', p.evaluate("""async () => { let cb; const g = navigator.geolocation; Object.defineProperty(navigator, 'geolocation', { configurable:true, value:{ watchPosition:f => { cb = f; return 1; }, clearWatch(){}, getCurrentPosition(){} } }); activateRealGps(true); await new Promise(r => setTimeout(r, 300)); if(cb) cb({ coords:{ latitude:10, longitude:10, accuracy:50 } }); return S.gpsLat > 30; }"""))
    w = p.evaluate("""() => { const n = GPS_EXT.info(), bad = nm('GPGGA,1,1000.0,N,02000.0,E,1,9,1,1,M,,M,,').replace('1000.0', '1100.0'); GPS_EXT.feed(bad); GPS_EXT.feed('$GPGGA,1,1000.0,N,02000.0,E,1,9,1,1,M,,M,,\\r\\n'); const m = GPS_EXT.info(); return [m.wrong - n.wrong, m.lat]; }""")
    ok('a damaged sentence, or one without checksum, is refused', w[0] == 2 and w[1] > 30, w)
    p.evaluate("S.scanning = true"); p.evaluate("GPS_EXT.useStart()"); ok('no move of the line during a survey', p.evaluate('[S.startLat, S.startLon]') == line); p.evaluate("S.scanning = false"); p.wait_for_function("GPS_EXT.live()", timeout=30000); p.evaluate("S.scanning = false; GPS_EXT.live() && GPS_EXT.useStart()"); ok('the line starts here when asked', abs(p.evaluate('S.startLat') - 30.044) < 1e-6)
    p.evaluate("FP.say = () => nm('GPGGA,101113.00,,,,,0,03,9.9,,M,,M,,')"); p.wait_for_function("GPS_EXT.info().fix === false"); ok('satellites lost: said so', not p.evaluate('GPS_EXT.live()'))
    for l in ('en', 'fr', 'es'):
        p.evaluate(f"setLanguage('{l}')"); p.wait_for_timeout(400); p.evaluate("connectSerialNmeaGps()"); p.wait_for_timeout(500); t = p.inner_text('#gpsExtCard'); ok(l + ': no Arabic on the card', not any('؀' <= c <= 'ۿ' for c in t), t[:400])
    p.evaluate("GPS_EXT.disconnect()"); p.wait_for_timeout(500); ok('disconnected and the port closed', p.evaluate('!GPS_EXT.isOpen() && FP.closed'))
    p.evaluate("FP.right = 1; GPS_EXT.setCfg({baud:9600}); GPS_EXT.connect()"); p.wait_for_timeout(5200); ok('a port that is not a GPS is refused with a reason', p.evaluate('!GPS_EXT.isOpen()') and 'NMEA' in p.inner_text('#gpsExtCard'))
    ok('page width', p.evaluate("(() => { const c = document.getElementById('gpsExtCard'); return c.scrollWidth <= c.clientWidth + 1; })()")); ok('no page errors', not errs, errs[:3]); b.close()
print('failed:', bad or 'none'); raise SystemExit(bool(bad))
