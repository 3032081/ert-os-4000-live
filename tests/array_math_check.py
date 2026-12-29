from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.route("http**://**/*", lambda route: route.abort())
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    page.evaluate("enterApp('new_gps')")
    # docs/science/k-depth.md, Edwards median-depth table and signed half-space sum
    from math import pi, hypot, isclose
    for arr,ref in dict(wenner=.519,schlum=.519,dipole=.416,gradient=None,pole_dipole=.519,pole_pole=.866).items():
        depth,rows=page.evaluate("""arr=>{
            document.getElementById('selArray').value=arr;
            document.getElementById('selCount').value='16';
            Object.assign(S,{unit:'m',spacingVal:2,targetDepthM:100});
            rebuildSurvey();
            return [effDepth(),S.readings.map(q=>[q.a,q.b,q.m,q.n,q.k,q.z,q.v,q.i,q.rho])];
        }""",arr)
        assert rows,arr
        if ref:
            assert abs(min(q[5] for q in rows)/2-ref)<.003,arr
        depths=[]
        for a,b,m,n,k,z,v,i,rho in rows:
            terms=[(sign,2*abs(x-y)) for x,y,sign in [(a,m,1),(b,m,-1),(a,n,-1),(b,n,1)] if x and y]
            def response(h):
                return sum(s/hypot(d,2*h) for s,d in terms)
            factor=2*pi/abs(response(0))
            assert abs(k-factor)<.051
            assert abs(factor*v/i-rho)<=factor*(.0051 if v>=10 else .000051)/i
            lo,hi=0,100
            for _ in range(48):
                mid=(lo+hi)/2
                if response(mid)/response(0)>.5:
                    lo=mid
                else:
                    hi=mid
            assert abs(z-mid)<.0051
            depths.append(mid)
        assert isclose(depth,max(depths),abs_tol=1e-7)
    browser.close()
