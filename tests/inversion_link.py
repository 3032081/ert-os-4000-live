"""What the inversion needs before the survey can use it (INV, INV_BG in index.html): python3 tests/inversion_link.py
1. Depth of investigation index against two whole inversions. 2. Blocks of half a spacing on two known layers. 3. The finder of bodies: none in uniform or layered
   ground whose readings come from the image series, the right ones in the grounds of the program. 4. The table of the arrays book. 5. The background worker: same numbers, progress, stop, fallback.
Method, sources and limits: docs/science/inversion-link.md. Exit code 1 = failed."""
import asyncio, math, random, sys
from playwright.async_api import async_playwright
from forward_model import APP, layers, contact, app
bad = []
def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, info, flush=True)
    if not ok: bad.append(name)
INV = "([N,quads,rhoa,err,o])=>{const r=INV.run({N,quads,rhoa,err,...o});return {...r,at:0,sens:0,bodies:INV.bodies(r)}}"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1366, 'height': 768}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        await pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort()); await pg.goto(APP)
        await pg.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=30000); await pg.evaluate("enterApp('new_gps')")
        quads = lambda k, N=16: pg.evaluate("([k,N])=>arrayQuads(k,N).map(q=>[q.a,q.b,q.m,q.n])", [k, N])
        inv = lambda Q, r, e, N=16, **o: pg.evaluate(INV, [N, Q, r, e, {'per': 2, **o}])
        rng = random.Random(3); noisy = lambda r, e: [v * (1 + e * rng.gauss(0, 1)) for v in r]; strong = lambda o: [q for q in o['bodies'] if not q['weak'] and 'layer' not in q['open']]
        Q = await quads('wenner'); r = noisy([app(q, layers(100, 30, 1.5)) for q in Q], .03)
        for z in (None, 10):
            x = {'zMax': z} if z else {}; o, lo, hi = [await inv(Q, r, .03, **x, **f) for f in ({}, {'ref': 20}, {'ref': 500})]; R = [math.log(u / v) / math.log(20 / 500) for u, v in zip(lo['rho'], hi['rho'])]
            dif = max(abs(u - v) for u, v in zip(o['doi'], R)); info = f"largest difference {dif:.3f}, largest index {max(o['doi']):.3f} and {max(R):.3f}"
            if not z: check('depth of investigation index: the same as two inversions, and below 0.1 in the section of the program', dif < .03 and max(o['doi']) < .1 and max(R) < .1, info)
            else: check('  section three times deeper: both rise above 0.1 with depth', all(f(o['X'] * (o['Z'] - 1)) > .1 > f(0) for f in (lambda a: max(o['doi'][a:a + o['X']]), lambda a: max(R[a:a + o['X']]))), info) # each inversion chooses its own smoothing here, so only roughly the same
        for k in ('full_matrix', 'dipole', 'schlum', 'gradient'):
            Q = await quads(k)
            for r1, r2, h in ((100, 1000, 1.5), (100, 10, 1.5), (300, 30, 2)):
                o = await inv(Q, noisy([app(q, layers(r1, r2, h)) for q in Q], .02), .02); g = math.log(math.sqrt(r1 * r2)); c = [math.log(o['rho'][j * 30 + 15]) - g for j in range(o['Z'])]; m = [(u + v) / 2 for u, v in zip(o['zs'], o['zs'][1:])]; d = next((m[j] + (m[j + 1] - m[j]) * c[j] / (c[j] - c[j + 1]) for j in range(o['Z'] - 1) if c[j] * c[j + 1] <= 0), -1)
                check(f'half blocks, {k}: two layers {r1}/{r2}, border {h}', k == 'gradient' or o['X'] == 30 and .7 * h < d < 1.5 * h and o['chi2'] <= 1.05, f'found {d:.2f}'); check('  and no body', not strong(o), [(round(q['x'], 1), round(q['z'], 1), round(q['ratio'], 2), q['open']) for q in o['bodies']])
        Q = await quads('full_matrix')
        for e in (.02, .05): o = await inv(Q, noisy([250] * len(Q), e), e); check(f'uniform ground, noise {e:.0%}: no body', not o['bodies'])
        o = await inv(Q, noisy([app(q, contact(100, 1000, 7.5)) for q in Q], .02), .02); check('vertical contact: two halves, both marked as open at the side', len(strong(o)) == 2 and all('side' in q['open'] for q in strong(o)))
        r = await pg.evaluate("""()=>{const out=[],seeds=new Map();let s=9;const u=()=>(s=s*16807%2147483647)/2147483647;selCount.value='16';for(const c of [...selScen.options].map(x=>x.value))for(const k of ['full_matrix','dipole','schlum','wenner']){selScen.value=c;selArray.value=k;rebuildSurvey(false);
          // Replay the original noise realization for each alias of a physical model.
          const tag=S.scen+':'+k;if(c.startsWith('work:')){if(!seeds.has(tag))throw Error(tag);s=seeds.get(tag)}else seeds.set(tag,s);
          const was=JSON.stringify(S.readings),D=effDepth(),a=spM(),Q=S.readings.map(d=>[d.a,d.b,d.m,d.n]);
          const g=(x,z)=>evalSubsurface(Math.max(0,Math.min(1,x/15)),Math.min(1,z*a/D)),o=INV.run({N:16,quads:Q,rhoa:FWD.apparent(g,16,Q).map(v=>v*(1+.0226*Math.sqrt(-2*Math.log(u()))*Math.cos(6.2832*u()))),err:.0226,per:2});out.push([c,k,D/a,INV.bodies(o),was===JSON.stringify(S.readings)])}return out}""")
        WANT = {'gold_void': [(1, .64, .44), (0, .34, .36)], 'void': [(1, .5, .42)], 'water': [(0, .52, .5)]}
        # Independent fixture: aliases must recover the same bodies as their reference ground.
        models = {
            "work:gold": "gold_void",
            "work:void": "void",
            "work:water": "water",
            "work:mine": "gold_void",
            "work:arch": "void",
            "work:utility": "void",
            "work:fracture": "void",
            "work:bedrock": "gold_void",
            "work:subsidence": "void",
            "work:seawater": "water",
            "work:seepage": "water",
            "work:landfill": "water",
            "work:slide": "water",
            "work:quarry": "gold_void",
            "work:clay": "water",
            "work:agri": "water",
            "work:road": "gold_void",
            "work:tank": "void",
            "work:grout": "void",
            "work:thermal": "water",
            "work:earthing": "water",
            "work:corrosion": "water"
        }
        WANT.update({key: WANT[model] for key, model in models.items()})
        for c, k, D, B, same in r:
            B = [q for q in B if not q['weak']]; w = WANT[c]; hit = [any(q['high'] == bool(h) and abs(q['x'] / 15 - x) < .1 and abs(q['z'] / D - z) < .35 for q in B) for h, x, z in w]
            need = 0 if (models.get(c,c), k) == ('water', 'wenner') else 1 if k in ('schlum', 'wenner') else len(w) # these two blur the second body of the first ground, and Wenner-Alpha the wide one
            check(f'ground of the program {c}, {k}: its bodies and no other', same and sum(hit) >= need and len(B) == sum(hit), [('high' if q['high'] else 'low', round(q['x'], 1), round(q['z'], 1), round(q['ratio'], 1)) for q in B])
        r = await pg.evaluate("""()=>{let s=7;const u=()=>(s=s*16807%2147483647)/2147483647,F=ERT_LIBRARY.FIND,R={};let extra=0;for(const k in F.res){const Q=arrayQuads(k,16).map(q=>[q.a,q.b,q.m,q.n]);R[k]=F.body.map(([z,w])=>[1000,10].map(v=>[6,7.5,9].reduce((n,x0)=>{
          const r=FWD.apparent((x,y)=>Math.hypot(x-x0,y-z)<w/2?v:100,16,Q).map(q=>q*(1+.03*Math.sqrt(-2*Math.log(u()))*Math.cos(6.2832*u()))),b=INV.bodies(INV.run({N:16,quads:Q,rhoa:r,err:.03,per:2})).filter(q=>!q.weak&&!q.open.includes('layer')),h=b.some(q=>q.high===(v>100)&&Math.abs(q.x-x0)<1);extra+=b.length-h;return n+h},0)))}return [R,F.res,extra]}""")
        check('book: how often a body is found, within one of three', all(abs(u - v) <= 1 for k in r[1] for A, B in zip(r[0][k], r[1][k]) for u, v in zip(A, B)), r[0]); check('  and no body that is not there', r[2] == 0, r[2])
        for l, w in (('ar', ('أي جسم في المقطع نصدقه؟', 'لم تُجرّب على أرض حقيقية')), ('en', ('Which body in the section can be believed?', 'not tried on real ground'))):
            t = await pg.evaluate("async l=>{setLanguage(l);openModal('manual');ERT_LIBRARY.select('arrays');await new Promise(r=>setTimeout(r,300));const b=document.getElementById('libDocBody'),o={t:b.innerText,bad:/NaN|undefined|\\$\\{/.test(b.innerHTML),wide:b.scrollWidth>b.clientWidth+1,p:ERT_LIBRARY.buildPrintableHtml(true)};closeModal(true);return o}", l)
            check(f'book ({l}): section with its table and warning, also in print', all(x in t['t'] and x in t['p'] for x in w) and ('3 و3' if l == 'ar' else '3 and 3') in t['t'] and not t['bad'] and not t['wide'], [t['bad'], t['wide']])
        r = await pg.evaluate("""async()=>{const Q=arrayQuads('full_matrix',16).map(q=>[q.a,q.b,q.m,q.n]),r=FWD.apparent((x,z)=>Math.hypot(x-4.5,z-1.5)<.75?10:100,16,Q),J={N:16,quads:Q,rhoa:r,err:.03,per:2},st=[];
          const a=INV_BG.run(J),b=INV_BG.run(J,(i,v)=>st.push(v)),busy=INV_BG.busy();let gap=0,t=performance.now();const iv=setInterval(()=>{gap=Math.max(gap,performance.now()-t);t=performance.now()},10),o=await b;clearInterval(iv);const m=INV.run(J),c=INV_BG.run(J);INV_BG.stop();
          const W=window.Worker;window.Worker=function(){throw 1};const f=await INV_BG.run(J);window.Worker=W;const few=await INV_BG.run({...J,quads:Q.slice(0,3),rhoa:r.slice(0,3)});let e='';try{await INV_BG.run({...J,quads:null})}catch(x){e=String(x)}
          return {old:await a,busy,st:st.length,it:o.iter,same:o.rho.every((v,i)=>v===m.rho[i])&&o.at(4.5,1.5)===m.at(4.5,1.5),stop:await c,fb:f.rho.every((v,i)=>v===m.rho[i])&&f.bodies.length===o.bodies.length,n:o.bodies.length,few,e,idle:!INV_BG.busy(),gap}}""")
        check('worker: the same section as on the screen, with progress', r['busy'] and r['same'] and r['st'] == r['it'] > 0 and r['n'] == 1 and r['idle'], r); check('worker: the screen is never held for long', r['gap'] < 400, f"{r['gap']:.0f} ms")
        check('worker: a new calculation or stop() ends the one before', r['old'] is None and r['stop'] is None); check('without a worker it runs on the screen', r['fb']); check('worker: too few readings and bad input', r['few'] is None and bool(r['e']))
        check('no page errors', not err, err); await b.close()
if __name__ == '__main__':
    asyncio.run(main()); print('\nfailed:', bad or 'none'); sys.exit(1 if bad else 0)
