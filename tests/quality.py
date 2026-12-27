"""Quality of a reading (QC in index.html) against known results. Run from any folder: python3 tests/quality.py
1. Repeats and pairs of known noise. 2. The error model gives back the a and b that made the noise. 3. Reciprocal readings are equal over uneven ground (forward model).
4. Contact and stake position against published figures (LaBrecque and others 2007; Zhou and Dahlin 2003). 5. The tables of the arrays book are calculated again; book in
Arabic and English. Method, sources and limits: docs/science/quality.md. Not tested: real ground or a real instrument. Takes about 2 minutes. Exit code 1 = failed."""
import asyncio, math, sys
from playwright.async_api import async_playwright
from forward_model import APP
bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, info, flush=True)
    if not ok: bad.append(name)
RND = "let s=seed;const u=()=>{s=(s*1664525+1013904223)%4294967296;return (s+.5)/4294967296},g=()=>Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u());"
PAIRS = "([seed,n,a,b])=>{" + RND + "const P=Array.from({length:n},(_,i)=>{const r=Math.pow(10,-2+3*i/n)*(i%2?-1:1),e=a+b*Math.abs(r);return [r+e*g(),r+e*g()]}),m=QC.model(P);return [m.a,m.b,m.groups.length]}"
# Two bodies, 1000 and 10 in 100 ohm-m, 16 electrodes, a = 5 m, 30 mA, Dipole-Dipole. Each reading twice, with noise of sv mV and 1%; the inversion gets its error in three ways
DEMO = "([seed,sv])=>{" + RND + r"""const N=16,a=5,Q=arrayQuads('dipole',N).map(q=>[q.a,q.b,q.m,q.n]),R=(x,z)=>Math.hypot(x-5,z-1.5)<.75?1000:Math.hypot(x-10,z-1.5)<.75?10:100;
const K=Q.map(q=>2*Math.PI*a/Math.abs(arrTerms(...q).reduce((s,[g,r])=>s+g/r,0))),r=FWD.apparent(R,N,Q).map((v,i)=>v/K[i]),A=sv/30,sig=r.map(v=>A+.01*Math.abs(v)),n1=r.map((v,i)=>v+sig[i]*g()),n2=r.map((v,i)=>v+sig[i]*g());
const m=QC.model(r.map((v,i)=>[n1[i],n2[i]])),mean=r.map((v,i)=>(n1[i]+n2[i])/2),d=mean.map(v=>QC.rel(v,m,.01)),flat=Math.sqrt(d.reduce((s,x)=>s+x*x,0)/d.length);
const run=err=>{const v=INV.run({N,quads:Q,rhoa:mean.map((v,i)=>v*K[i]),err}),B=INV.bodies(v),hit=(b,hi,x)=>b.high===hi&&Math.abs(b.x-x)<1.2&&Math.abs(b.z-1.5)<1;let t=0,n=0;
for(let l=0;l<v.Z;l++)for(let i=0;i<v.X;i++)if(i+1>v.cov[l][0]&&i<v.cov[l][1]){t+=Math.log(v.rho[l*v.X+i]/R(i+.5,(v.zs[l]+v.zs[l+1])/2))**2;n++}
return [+B.some(b=>hit(b,true,5)),+B.some(b=>hit(b,false,10)),B.filter(b=>!hit(b,true,5)&&!hit(b,false,10)).length,Math.exp(Math.sqrt(t/n))]};return {each:run(d),flat3:run(.03),flatRms:run(flat)}}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1366, 'height': 768}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort()); await pg.goto(APP)
        await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000); await pg.evaluate("enterApp('new_gps')")
        r = await pg.evaluate("()=>[QC.repeat([9,10,11]),QC.repeat([5]),QC.pair(-9,-11),QC.model([[1,1]])]")
        check('repeats 9, 10, 11: mean 10, scatter 1, error of the mean 0.577', r[0]['mean'] == 10 and abs(r[0]['sd'] - 1) < 1e-12 and abs(r[0]['se'] - 1 / math.sqrt(3)) < 1e-12 and r[1]['se'] is None)
        check('pair 9 and 11: error 1, difference 20%; too few pairs give no model', r[2] == {'r': 10, 'e': 1, 'pct': 20} and r[3] is None, r[2])
        s = await pg.evaluate("()=>{const seed=5;" + RND + "let a=0,b=0;const n=20000;for(let i=0;i<n;i++){const x=10+g(),y=10+g();a+=QC.pair(x,y).e**2;b+=((x+y)/2-10)**2}return [Math.sqrt(a/n),Math.sqrt(b/n)]}")
        check('half difference (RMS over 20000 pairs) = real error of the mean of two = 0.707 of the noise', all(abs(v - math.sqrt(.5)) < .012 for v in s), [round(v, 4) for v in s])
        for a, k in ((1e-3, .01), (1e-2, .02), (1e-3, .05)):
            v = [await pg.evaluate(PAIRS, [i * 7919, 600, a, k]) for i in range(1, 9)]; A, B = (sum(x[i] for x in v) / len(v) * math.sqrt(2) for i in (0, 1))
            check(f'model of 600 pairs gives back a = {a} ohm, b = {k}', abs(A / a - 1) < .15 and abs(B / k - 1) < .15, [f'{A:.2e}', round(B, 4)])
        v = await pg.evaluate("()=>[[...Array(60)].map((_,i)=>[i+1,(i+1)*1.02]),[...Array(60)].map((_,i)=>[i+10,i+10.2]),[...Array(60)].map((_,i)=>[i+1,i+1])].map(P=>QC.model(P))")
        check('share only, fixed error only, no error', abs(v[0]['b'] - .01 / 1.01) < 1e-4 and v[0]['a'] < 1e-6 and abs(v[1]['a'] - .1) < 1e-6 and v[1]['b'] < 1e-6 and v[2]['a'] == v[2]['b'] == 0, [[x['a'], x['b']] for x in v])
        v = await pg.evaluate("""()=>{const R=(x,z)=>Math.hypot(x-6.2,z-1.5)<.75?5000:z>2?20:x<8?100:300;return ['dipole','wenner','schlum','gradient'].map(k=>{const Q=arrayQuads(k,16).map(q=>[q.a,q.b,q.m,q.n]),K=q=>2*Math.PI/arrTerms(...q).reduce((s,[g,r])=>s+g/r,0),
          P=Q.map(([a,b,m,n])=>[m,n,a,b]),f=FWD.apparent(R,16,Q),g=FWD.apparent(R,16,P);return Math.max(...f.map((v,i)=>QC.pair(v/K(Q[i]),g[i]/K(P[i])).pct))})}""")
        check('uneven ground: a reading and its reciprocal are equal, so the difference is measuring error only', max(v) < 1e-6, max(v))
        v = await pg.evaluate("()=>[QC.loaded(1e4,1e4,1e7),QC.loaded(0,0,1e7)]")
        check('contacts of 10 kohm, input 10 Mohm: 0.2% (LaBrecque and others 2007)', abs(100 * (1 - v[0]) - .2) < .005 and v[1] == 1, round(100 * (1 - v[0]), 3))
        R = lambda B, A, M, N: 1 / abs(A - M) - 1 / abs(B - M) - 1 / abs(A - N) + 1 / abs(B - N); one = 100 * (R(0, 1, 1.9, 3) / R(0, 1, 2, 3) - 1)
        check('Dipole-Dipole n = 1, stake moved a tenth of the spacing: more than 20% (Zhou and Dahlin 2003), 25% in the book', 20 < one and round(one) == 25, round(one, 1))
        T = [x[2] for x in await pg.evaluate("ERT_LIBRARY.qcRows()")]; V = 30 * 100 / (math.pi * 60 * 5); z = lambda c, i: 100 * (i / (i + 2 * c) - 1)
        P = lambda i: 200 * abs(i / (i + 4e5) - i / (i + 4e3)) / (i / (i + 4e5) + i / (i + 4e3)); w = [[5 / V, 5 / V, 5 * math.sqrt(2) / V], [z(2e4, 1e7), 0, 0], [z(2e5, 1e7), 0, P(1e7)], [z(2e5, 2e8), 0, P(2e8)], [100 * (R(0, 5, 19.5, 25) / R(0, 5, 20, 25) - 1), 0, 0]]
        check('book table: what each check sees', all(abs(x - y) < 1e-6 for t, u in zip(T, w) for x, y in zip(t, u)) and round(T[4][0]) == 15 and round(V, 1) == 3.2, [[round(x, 2) for x in t] for t in T])
        kept = {k[2]: k[3:] for k in await pg.evaluate("ERT_LIBRARY.QC_DEMO")}
        for sv in (.1, .05):
            S = [await pg.evaluate(DEMO, [i * 7919, sv]) for i in range(1, 11)]; now = {k: [sum(x[k][i] for x in S) for i in (0, 1, 2)] + [round(sum(x[k][3] for x in S) / 10, 2)] for k in S[0]}
            if sv == .1: check('book table: three ways to give the inversion its error', all(now[k][:3] == kept[k][:3] and abs(now[k][3] - kept[k][3]) < .011 for k in kept), now)
            else: check('book: with half of the noise 3% is nearly as good, one mean still loses the body', now['flat3'][:2] == now['each'][:2] == [10, 10] and abs(now['flat3'][3] - now['each'][3]) < .05 and now['flatRms'][0] < 5, now)
        for l in ('ar', 'en'):
            t = await pg.evaluate("""async l=>{setLanguage(l);openModal('manual');ERT_LIBRARY.select('arrays');await new Promise(r=>setTimeout(r,300));const b=document.getElementById('libDocBody');
              const o={t:b.innerText,nan:/NaN|undefined|Infinity/.test(b.innerHTML),wide:b.scrollWidth>b.clientWidth+1,p:ERT_LIBRARY.buildPrintableHtml(true)};closeModal(true);return o}""", l)
            w = ('جودة القراءة: كيف نعرف خطأ كل قراءة؟', 'الفرق الصغير لا يثبت أن القراءة صحيحة', 'البرنامج لا يعطي خطأ لكل قراءة في المسح') if l == 'ar' else ('Quality of a reading: how do we know the error of each one?', 'A small difference does not prove that the reading is right', 'The program gives no error for each reading in a survey')
            check(f'book ({l}): section and its warnings, also in print', all(x in t['t'] and x in t['p'] for x in w) and not t['nan'] and not t['wide'], [[x in t['t'], x in t['p']] for x in w] + [t['nan'], t['wide']])
        check('no page errors', not err, err); await b.close()
if __name__ == '__main__':
    asyncio.run(main()); print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
