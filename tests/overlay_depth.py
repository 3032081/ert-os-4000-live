from pathlib import Path
from playwright.sync_api import sync_playwright

html = (Path(__file__).resolve().parents[1] / 'index.html').read_text(encoding='utf8')
src = 'function drawGeoDepthOverlay' + html.split('function drawGeoDepthOverlay',1)[1].split('\n}',1)[0] + '\n}'
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    p = browser.new_page()
    p.set_content('<canvas id="geoDepthCanvas"></canvas>')
    p.add_script_tag(content=src)
    for mode, rows in [('2d',14), ('3d',10)]:
        for fraction in (1, .5, .2):
            mask, samples = p.evaluate("""([ugStyle,volSliceZ])=>{
              const mask=[], samples=[];
              Object.assign(window,{
                MAP_OFF:false, REAL:{marks:()=>[]},
                S:{ugStyle,volSliceZ,count:2,electrodes:[{lat:0,lon:0},{lat:0,lon:100}],heatAlpha:1},
                map:{getCenter:()=>({lat:0,lng:0}),getPitch:()=>60,getBearing:()=>0,project:([x,y])=>({x,y})},
                prepCanvas:c=>({ctx:c.getContext('2d'),W:300,H:150}),
                offsetLL:(lat,lon,b,d)=>({lat,lon:lon+d}),bearingLL:()=>0,
                effDepth:()=>20,spM:()=>1,revealFrac:()=>1,
                isCellMeasured:(x,z)=>{mask.push(z);return true},
                shownRho:(x,z)=>samples.push(z),evalVolume:(x,y,z)=>samples.push(z),
                ertColor:()=>'blue'
              });
              drawGeoDepthOverlay();
              return [mask,samples]
            }""",[mode,fraction])
            expected = [(i+.5)*fraction/rows for i in range(rows)] * (1 if mode=='2d' else 2)
            assert len(mask)==len(samples)==len(expected)
            assert mask==samples and all(abs(a-b)<1e-9 for a,b in zip(samples,expected)), (mode,fraction,max(samples))
    browser.close()
