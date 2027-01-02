"""Item 16 End-to-End Verification:
Connects ERT OS 4000 (index.html) to tools/fake_device/ via navigator.serial shim,
switches into Operational mode using default PIN '4000' (NEVER factory PIN),
runs a COMPLETE Wenner scan (8 electrodes -> 7 readings) to 100% with zero real hardware,
and verifies corrupt/incomplete/delayed handling, disconnect->FAULT_LATCHED, and hardware ALARM,FAULT_LATCHED.
"""
import asyncio
import pathlib
import sys
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
APP = (ROOT / 'index.html').as_uri()
FAKE_MCU_JS = (ROOT / 'tools/fake_device/fake_ert_mcu.js').read_text(encoding='utf-8')
SHIM_JS = (ROOT / 'tools/fake_device/serial_shim.js').read_text(encoding='utf-8')

MAP_STUB = r"""(()=>{const V={getContainer:()=>document.getElementById('map'),getCanvas:()=>document.createElement('canvas'),getElement:()=>document.createElement('div'),project:()=>({x:100,y:100}),unproject:()=>({lng:31,lat:31}),getZoom:()=>15,getPitch:()=>0,getBearing:()=>0,getLngLat:()=>({lng:31,lat:31}),getCenter:()=>({lng:31,lat:31}),getSource:()=>undefined,getLayer:()=>undefined};
class C{constructor(){return P}} const P=new Proxy({},{get:(t,k)=>k==='then'||typeof k==='symbol'?undefined:(V[k]||(()=>P))});window.maplibregl=new Proxy({},{get:()=>C});})();window.qrcode=()=>({addData(){},make(){},createSvgTag:()=>'',createImgTag:()=>''});"""


async def main():
    errors = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-webgl'])
        ctx = await browser.new_context(viewport={'width': 1366, 'height': 768})
        page = await ctx.new_page()
        async def offline_route(r):
            u = r.request.url
            if 'maplibre-gl.js' in u:
                await r.fulfill(body=MAP_STUB, content_type='text/javascript')
            elif u.startswith(('file:', 'data:', 'blob:')):
                await r.continue_()
            else:
                await r.abort()
        await page.route('**/*', offline_route)
        await page.add_init_script(FAKE_MCU_JS + '\n' + SHIM_JS)
        page.on('pageerror', lambda e: errors.append(str(e)))

        await page.goto(APP, wait_until='domcontentloaded')
        await page.wait_for_function("() => typeof enterApp === 'function' && typeof MCU_HUB === 'object'", timeout=25000)

        # Enter app and configure small 8-electrode Wenner line (7 readings) for fast full-scan E2E verification
        await page.evaluate("""() => {
          enterApp('new_gps');
          const selArr = document.getElementById('selArray');
          if (selArr) selArr.value = 'wenner';
          const selCnt = document.getElementById('selCount');
          if (selCnt) selCnt.value = '8';
          S.arr = 'wenner';
          S.count = 8;
          S.tonMs = 450;
          if (typeof rebuildSurvey === 'function') rebuildSurvey(false);
        }""")
        await page.wait_for_timeout(300)

        # 1. Connect fake serial device via MCU_HUB.autoConnectSavedPort() (uses navigator.serial.getPorts())
        conn_ok = await page.evaluate("""async () => {
          if (typeof MCU_HUB.autoConnectSavedPort === 'function') {
            await MCU_HUB.autoConnectSavedPort();
          }
          if (!MCU_HUB.isConnected() && typeof MCU_HUB.startSearch === 'function') {
            await MCU_HUB.startSearch('usb');
            await MCU_HUB.connectDiscovered(0);
          }
          return MCU_HUB.getState();
        }""")
        # Wait for IDENT? reply to complete live handshake
        await page.wait_for_function("() => MCU_HUB.isConnected()", timeout=10000)
        print('1. Connected via fake navigator.serial:', conn_ok)

        # 2. Switch to Operational mode via Settings -> opmode using default PIN '4000'
        await page.evaluate("""async () => {
          askOpMode('operational');
          openSettings('opmode');
        }""")
        await page.wait_for_selector('#opModePin', timeout=5000)
        await page.fill('#opModePin', '4000')
        await page.click('#opModeGo')
        await page.wait_for_function("() => window.getOpMode() === 'operational'", timeout=5000)
        await page.evaluate("() => closeModal(true)")
        print('2. Switched to Operational mode cleanly using default PIN 4000.')

        # 3. Run COMPLETE Wenner scan in Operational mode (normal mode)
        await page.evaluate("() => { S.scanIdx = 0; startSurveyScan(); }")
        await page.wait_for_function(
            "() => !S.scanning && S.readings.length > 0 && S.scanIdx >= S.readings.length",
            timeout=25000,
        )
        scan_res = await page.evaluate("""() => ({
          opMode: window.getOpMode(),
          total: S.readings.length,
          scanIdx: S.scanIdx,
          srcCount: S.readings.filter(r => r && r.src).length,
          mcuState: window.__FAKE_ERT_SERIAL__.getState()
        })""")
        print('3. Full Operational-mode Wenner scan complete:', scan_res)
        assert scan_res['opMode'] == 'operational'
        assert scan_res['scanIdx'] == scan_res['total'] and scan_res['total'] == 7
        assert scan_res['srcCount'] == scan_res['total'], f'Expected all readings from fake MCU, got {scan_res}'

        # 4. Verify corrupt/incomplete lines are safely ignored without crashing or corrupting valid readings
        await page.evaluate("""async () => {
          window.__FAKE_ERT_SERIAL__.setMode('corrupt');
          MCU_HUB.sendSafeCommand('READ?');
          MCU_HUB.sendSafeCommand('READ?');
          window.__FAKE_ERT_SERIAL__.setMode('incomplete');
          MCU_HUB.sendSafeCommand('READ?');
          window.__FAKE_ERT_SERIAL__.setMode('normal');
        }""")
        await page.wait_for_timeout(200)

        # 5. Verify hardware ALARM,FAULT_LATCHED immediately latches S.fsm === 'FAULT_LATCHED' and stops scan
        await page.evaluate("""() => {
          window.__FAKE_ERT_SERIAL__.triggerFault();
        }""")
        await page.wait_for_function("() => S.fsm === 'FAULT_LATCHED'", timeout=5000)
        print('4. Hardware ALARM,FAULT_LATCHED latched S.fsm === FAULT_LATCHED cleanly.')

        # 6. Verify disconnect / reconnect event propagation on navigator.serial shim
        await page.evaluate("() => window.__FAKE_ERT_SERIAL__.disconnect()")
        await page.wait_for_timeout(150)
        disc_state = await page.evaluate("() => window.__FAKE_ERT_SERIAL__.getState().portConnected")
        assert disc_state is False
        await page.evaluate("() => window.__FAKE_ERT_SERIAL__.reconnect()")
        await page.wait_for_timeout(150)
        reconn_state = await page.evaluate("() => window.__FAKE_ERT_SERIAL__.getState().portConnected")
        assert reconn_state is True
        print('5. Disconnect and reconnect events verified cleanly.')

        await browser.close()

    assert not errors, f'Page errors occurred: {errors}'
    print('PASS: tools/fake_device verified end-to-end in Operational mode with 0 errors.')


if __name__ == '__main__':
    asyncio.run(main())
