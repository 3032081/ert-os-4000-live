import csv
import json
import shlex
from io import StringIO
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width, height, lang in [(1440, 960, 'ar'), (1280, 800, 'en')]:
        p = browser.new_page(viewport=dict(width=width, height=height), offline=True)
        p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
        p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
        p.evaluate("lang => {enterApp('new_gps'); setLanguage(lang)}", lang)
        p.wait_for_function('_entered')
        p.set_default_timeout(8000)

        for arr in ('wenner','dipole','schlum'):
            data = p.evaluate("""arr=>{
                Object.assign(S,{arr,count:32,spacingVal:2,unit:'m',startLat:10,startLon:20});
                S.grid.on=false; selCount.value='32'; selArray.value=arr; rebuildSurvey(false); // the program reads these two boxes
                S.scanIdx=17; S.unsaved=true; S.readings[2].active=false;
                return {rows:S.readings.slice(0,17).filter(r=>r.active!==false),
                    points:S.electrodes.map(e=>[e.lat,e.lon]),
                    csv:_buildSurveyCsvStr(), surfer:_buildSurferDat(), res:_buildRes2dinvDat('QA')};
            }""",arr)
            table=list(csv.DictReader(StringIO(data['csv'].lstrip('\ufeff'))))
            surfer=[shlex.split(line) for line in data['surfer'].splitlines()]
            assert surfer.pop(0)==['X_m','Y_m','Depth_Z_m','Rho_Ohm_m','Lat','Lon','Data_type','Elev_rel_surface_m']
            res=data['res'].splitlines()
            assert res[1]=='2.0000' and res[2]=='11' and int(res[3]) in {0,1,3,7}, res[1:6]
            assert 'SIMULATION' in res[0] and res[5:9]==['0','16','1','0']
            assert len(data['rows'])==len(table)==len(surfer)==len(res)-14==16
            for idx,(r,t,s,line) in enumerate(zip(data['rows'],table,surfer,res[9:])):
                assert len(t)==13 and len(s)==8 and int(t['Index'])==idx+1
                assert t['Data_type']==s[6]=='SIMULATION'
                assert [t[k] for k in ('X_m','Y_m','Depth_Z_m','Rho_Ohm_m','Lat','Lon')]==s[:6]
                assert list(map(float,s[:4]))==[r['x'],0,r['z'],r['rho']]
                assert float(s[7])==-r['z']
                j,f=divmod(r['x']/2,1)
                for axis in (0,1):
                    lo,hi=data['points'][int(j):int(j)+2]
                    assert abs(float(s[4+axis])-(lo[axis]*(1-f)+hi[axis]*f))<5.1e-8
                expected=[4]
                for key in 'abmn':
                    assert int(t[key.upper()])==r[key]
                    expected.extend([(r[key]-1)*2,0])
                assert list(map(float,line.split()))==expected+[r['rho']]
            with p.expect_download() as result:
                p.evaluate('exportFullBackup()')
            backup=json.loads(result.value.path().read_text(encoding='utf-8-sig'))
            assert backup['type']=='backup' and 'SIMULATION' in backup['notice']
            survey=next((f for f in backup['data']['files'] if f.get('arr')==arr), backup['data']['files'][0])
            assert survey.get('arr')==arr and survey.get('spacingVal')==2 and survey.get('count')==32 and survey.get('scanIdx')==17, survey
            assert p.evaluate('f=>okSurvey(f)',survey)
            print(lang,arr,'16 included readings, 1 excluded, session metadata checked')
        p.close()
    browser.close()
