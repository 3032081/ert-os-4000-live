"""Offline Chromium regression for 3D slicing. Run with Python, Playwright and Pillow."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64
from io import BytesIO
from PIL import Image
import os

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.getenv("SHOTS", "shots"))
OUT.mkdir(exist_ok=True)
errors = []

def capture(page, canvas, name):
    data = page.locator(canvas).evaluate("c => c.toDataURL()")
    im = Image.open(BytesIO(base64.b64decode(data.split(',')[1]))).convert("RGBA")
    im.save(OUT / (name + ".png"))
    return im

def test():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        page = browser.new_page(viewport={"width":1280,"height":900}, offline=True)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_default_timeout(4000)
        page.goto((ROOT/"index.html").as_uri(), wait_until="domcontentloaded")
        run(page)
        browser.close()
    assert not errors, errors

# Observe native canvas endpoints after the CSS-to-backing-store transform.
SETUP = """() => {
    rebuildSurvey();
    S.scanIdx=S.readings.length;
    if(!S.scanIdx) throw Error('No simulated readings');
    Object.assign(S.grid,{on:true,n:5,view:'cut',vol:null,lines:Array.from({length:5},(_,j)=>
        S.readings.map(d=>({...d,rho:100+500*d.xN+40*j+250*d.zN})))});
    S.colorPal='ert4k';
    S.isoOnly=false;
    window.frames3d=[];
    const proto=CanvasRenderingContext2D.prototype;
    for(const name of ['moveTo','lineTo']){
        const native=proto[name];
        proto[name]=function(x,y){
            if(this.canvas.id===window.watched && /^(rgba?\\((148, 163, 184|254, 240, 138|186, 230, 253|212, 175, 55),)/.test(this.strokeStyle)){
                const p=new DOMPoint(x,y).matrixTransform(this.getTransform());
                const m=this.lineWidth*this.getTransform().a/2;
                frames3d.push([p.x,p.y,Math.min(p.x,p.y,this.canvas.width-p.x,this.canvas.height-p.y)-m]);
            }
            return native.apply(this,arguments);
        }
    }
}"""

STEP = """async ([grid,axis,value])=>{
    const id=a=>grid?'gs_c'+a.toLowerCase():'tmCut'+a;
    const input=a=>document.getElementById(id(a));
    window.frames3d=[];
    if(value==='half'||value==='reset'){
        const label=value==='half'?'½ '+axis:'↺ الكل 100%';
        const b=[...document.querySelectorAll('#tmCutPanel button')].find(b=>b.textContent.trim()===label);
        if(!b) throw Error(label+' missing');
        b.click();
    }else{
        const e=input(axis);
        e.value=value;
        e.dispatchEvent(new Event('input',{bubbles:true}));
    }
    await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
    const vals=[...'XYZ'].map(a=>{
        const v=+input(a).value;
        const s=grid?S.grid['c'+a.toLowerCase()]:S['volSlice'+a];
        if(Math.round(100*(s??1))!==v) throw Error('state mismatch '+a);
        if(!grid&&document.getElementById(id(a)+'v').textContent!==v+'%') throw Error('label mismatch '+a);
        return v;
    });
    const n=grid||vals.some(v=>v<100)?48:24;
    if(frames3d.length<n) throw Error('wire points '+frames3d.length+' expected '+n);
    const margin=Math.min(...frames3d.map(p=>p[2]));
    if(!(margin>0)) throw Error('wire clipped: '+margin);
    return {vals,margin};
}"""

def run(page):
    page.evaluate(SETUP)
    for mode,canvas,base in [('grid','gridCanvas',0),('tomo','tomoCanvas',100)]:
        grid = mode=='grid'
        page.evaluate("""mode=>{
            S.tomoMode='3d';
            window.watched=mode==='grid'?'gridCanvas':'tomoCanvas';
            openModal(mode);
            if(mode==='grid') gridSet('view','cut');
        }""", mode)
        page.locator('#'+canvas).wait_for(state="visible")
        page.wait_for_timeout(450)
        def step(axis,v):
            return page.evaluate(STEP,[grid,axis,v])
        for axis in 'XYZ':
            step(axis,base)
        original = capture(page,'#'+canvas,mode+'-full')
        w,h=original.size
        points=[(x,y) for x in (2,w-3) for y in (2,h//2,h-3)]
        background=[original.getpixel(p) for p in points]
        print(mode,original.size,'edge samples',background)
        assert all(p[-1]==255 for p in background)
        for i,axis in enumerate('XYZ'):
            low=0 if grid else (15,15,20)[i]
            margins=[]
            for requested in sorted({0,low,25,50,75,100}):
                result=step(axis,requested)
                margins.append(result['margin'])
                expected=[base]*3
                expected[i]=max(requested,low)
                assert result['vals']==expected,(mode,axis,requested,result)
                if requested==0 and low:
                    print('DISCREPANCY Volume',axis,'0% clamped to',low,'%')
                im=capture(page,'#'+canvas,f'{mode}-{axis}-{expected[i]}')
                assert im.size==original.size
                assert [im.getpixel(p) for p in points]==background,(mode,axis,requested)
                if requested==50:
                    assert im.tobytes()!=original.tobytes(),(mode,axis,'unchanged')
            print(mode,axis,'minimum wire margin px',round(min(margins),2))
            step(axis,base)
        if not grid:
            expected=[100]*3
            for i,axis in enumerate('XYZ'):
                expected[i]=(55,55,60)[i]
                actual=step(axis,'half')['vals']
                assert actual==expected,actual
                print('DISCREPANCY ½',axis,'sets',actual[i],'%')
                capture(page,'#'+canvas,'half-'+axis)
            assert step('X','reset')['vals']==[100]*3
            assert capture(page,'#'+canvas,'reset').tobytes()==original.tobytes()
        page.evaluate('closeModal(true)')

if __name__=='__main__':
    test()
