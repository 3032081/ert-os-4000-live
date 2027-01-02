"""Step 1: every flat drawing of index.html (EMO_ICO, SET_ICO, WORK_ICO, OP_ICO) as its separate shapes. python3 tools/icons3d/extract.py OUT"""
import base64, json, pathlib, sys
from playwright.sync_api import sync_playwright
out = pathlib.Path(sys.argv[1]); out.mkdir(exist_ok=True); URL = (pathlib.Path(__file__).resolve().parents[2] / 'index.html').as_uri()
JS = r'''async([N])=>{const all={},put=(g,k,v)=>{if(typeof v==='string')all[g+':'+k]=v.replace(/^<svg[^>]*>|<\/svg>$/g,'')};
for(const k in EMO_ICO)put('e',k,EMO_ICO[k]);for(const k in SET_ICO)put('s',k,SET_ICO[k]);for(const k in WORK_ICO)put('w',k,WORK_ICO[k]);for(const k in OP_ICO)put('o',k,OP_ICO[k]);
window.__i3=async key=>{const s=document.createElementNS('http://www.w3.org/2000/svg','svg');s.setAttribute('viewBox','-4 -4 56 56');s.setAttribute('width',N);s.setAttribute('height',N);s.innerHTML=all[key];
 const L=[...s.querySelectorAll('path,circle,rect,ellipse,line,polygon,polyline,text')],get=(e,a)=>{for(;e&&e.getAttribute;e=e.parentNode){const v=e.getAttribute(a);if(v)return v}return null},R=[];
 for(const e of L){const f=get(e,'fill'),t=get(e,'stroke');if(t&&t!=='none'){if(!f)e.setAttribute('fill','none');else if(f!=='none')e.setAttribute('stroke','none')}e.style.visibility='hidden'}
 for(const e of L){e.style.visibility='visible';const u='data:image/svg+xml,'+encodeURIComponent(new XMLSerializer().serializeToString(s)),i=new Image();i.src=u;await i.decode();const c=document.createElement('canvas');c.width=c.height=N;c.getContext('2d').drawImage(i,0,0);R.push(c.toDataURL());e.style.visibility='hidden'}return R};return all}'''
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(); p.route('http**://**/*', lambda r: r.abort()); p.route('**/icons3d.js', lambda r: r.abort()); p.goto(URL); p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=90000)
    A = p.evaluate(JS, [448]); seen = {}; M = {}
    for k, v in A.items():
        if v in seen: M[k] = seen[v]; continue
        n = seen[v] = M[k] = f'i{len(seen)}'; (out / n).mkdir(exist_ok=True)
        for j, u in enumerate(p.evaluate('k=>__i3(k)', k)): (out / n / f'{j:02}.png').write_bytes(base64.b64decode(u.split(',')[1]))
    (out / 'map.json').write_text(json.dumps(M, ensure_ascii=False)); print(len(A), 'names', len(seen), 'drawings')
