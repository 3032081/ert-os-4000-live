"""My position and compass in one button, as in Google Maps: position, compass, back to north; the compass is a pointer only."""
import os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
def ok(name, good, info=''):
    print(('ok   ' if good else 'FAIL ') + name, '' if good else str(info)[:300])
    if not good: bad.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); c = b.new_context(viewport=dict(width=1366, height=768), geolocation=dict(latitude=30.05, longitude=31.24, accuracy=8), permissions=['geolocation']); p = c.new_page(); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort())
    p.goto('file://' + ROOT + '/index.html'); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000); p.evaluate("enterApp('new_gps');HELP.set({on:false});setScreen('map');S.azDeg=35;rebuildSurvey()"); p.wait_for_timeout(1500)
    p.evaluate("()=>{S.gpsLat=30.05;S.gpsLon=31.24;map.jumpTo({bearing:0});S.locMode='off';_updateLocBtnUI();if(DeviceOrientationEvent.requestPermission)DeviceOrientationEvent.requestPermission=async()=>'granted'}")
    st = lambda: p.evaluate("[S.locMode,Math.round((map.getBearing()+360)%360),document.getElementById('gBtnLoc').classList.contains('on'),document.getElementById('gCompassNeedle').style.transform]")
    press = lambda: (p.click('#gBtnLoc'), p.wait_for_timeout(1500))
    press(); x = st(); ok('first press: my position, the map is not turned', x[0] == 'follow' and x[1] == 0 and x[2], x)
    press(); x = st(); ok('second press: compass; a computer without a sensor turns to the line and says so', x[0] == 'compass' and x[1] == 35 and 'حساس' in p.inner_text('#statusBanner'), (x, p.inner_text('#statusBanner')))
    press(); x = st(); ok('third press: back to my position, north on top', x[0] == 'follow' and x[1] == 0 and 'rotate(0deg)' in x[3].replace('-', ''), x)
    press(); ok('and round again', st()[0] == 'compass')
    p.evaluate("map.fire('dragstart')"); x = st(); ok('a pull of the map switches it off', x[0] == 'off' and not x[2], x); press(); ok('then the position again', st()[0] == 'follow')
    ok('the compass is a pointer, not a button', p.evaluate("(()=>{const e=document.getElementById('gBtnCompass');return e.tagName!=='BUTTON'&&!e.onclick&&e.offsetWidth===document.getElementById('gBtnLoc').offsetWidth})()"))
    p.screenshot(path='/tmp/loc.png', clip=dict(x=0, y=60, width=420, height=560)); ok('no page errors', not err, err[:2]); b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
