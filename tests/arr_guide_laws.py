from math import pi, isclose
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width, height, lang in [(1440, 960, 'en'), (390, 844, 'ar')]:
        p = browser.new_page(viewport=dict(width=width, height=height), has_touch=width < 500)
        p.route('http**://**/*', lambda r: r.abort())
        p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
        def boot():
            p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
            p.evaluate("lang => {enterApp('new_gps'); setLanguage(lang)}", lang)
        boot()

        p.wait_for_function('_entered')
        keys = p.evaluate('ARR_GUIDE.keys')
        for key in keys:
            spacing, rows = p.evaluate("""key=>{
                document.querySelectorAll('#selArray,select[data-sync="selArray"]').forEach(e=>e.value=key); document.querySelectorAll('#selCount,select[data-sync="selCount"]').forEach(e=>{if(![...e.options].some(o=>o.value==='14'))e.add(new Option('14','14')); e.value='14';}); S.arr=key; S.count=14; rebuildSurvey(false);
                return [spM(),S.readings.map(({a,b,m,n,k,rho,v,i})=>[a,b,m,n,k,rho,v,i])]
            }""",key)
            assert rows and spacing>0
            for a,b,m,n,k,rho,v,i in rows:
                finite = [e for e in (a,b,m,n) if e]
                assert len(set(finite)) == len(finite) and 1 <= min(finite)<=max(finite)<=14
                def inv(u,w):
                    return 1/(abs(u-w)*spacing) if u and w else 0
                expected = 2*pi/abs(inv(a,m)-inv(a,n)-inv(b,m)+inv(b,n))
                if key == 'wenner':
                    assert m-a == n-m == b-n
                    assert isclose(expected,2*pi*spacing*(m-a))
                assert abs(expected-k) <= (.000501 if expected<100 else .050001), (key,k,expected)
                assert i>0 and abs(expected*v/i-rho) <= expected*(.005001 if v>=10 else .000051)/i, (key,v,rho)
        p.locator('#btnArrGuide').click()
        p.evaluate("ARR_GUIDE.pick('wenner')")
        p.wait_for_function("document.querySelectorAll('#arrGuideBody .ag-tr-log [data-tri]').length>=3")
        labels = p.locator('#arrGuideBody .ag-len').all_text_contents()
        assert [s.split('=')[0].strip() for s in labels] == ['a','2a','3a','4a'], labels
        for n,s in enumerate(labels,1):
            assert isclose(float(s.split('=')[1].split()[0]),round(n*spacing,2))
        log = p.locator('#arrGuideBody .ag-tr-log')
        first = log.locator('[data-tri="0"]').text_content()
        assert all(ch in first for ch in 'ABMN')
        size = log.locator('[data-tri]').count()
        p.wait_for_function("n=>document.querySelectorAll('#arrGuideBody .ag-tr-log [data-tri]').length>n",arg=size)
        assert log.locator('[data-tri="0"]').text_content()==first
        assert log.evaluate("e=>e.scrollWidth<=e.clientWidth+1 && (e.scrollHeight<=e.clientHeight+1 || ['auto','scroll'].includes(getComputedStyle(e).overflowY))")
        print(width,lang,keys,size)
        p.close()
    browser.close()
