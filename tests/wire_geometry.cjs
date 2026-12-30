// No DOM: execute the app's projection and edge routines on synthetic dimensions.
// Run only with a trusted index.html. Face sampling and text are excluded.
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const html = fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
function span(a,b,from=0){
  const i=html.indexOf(a,from), j=html.indexOf(b,i+1);
  assert(i>=0 && j>i, a);
  return html.slice(i,j);
}
const grid=html.indexOf('function drawGrid3D('), vol=html.indexOf('function draw3DVolumeOn(');
const projectGrid=new Function('ctx','W','H','o','V',
  span('const { nx, ny, nz } = V','const col =',grid)+
  span('const iz = Math.max','const faceX',grid)+
  span('const wire =','if(o.view',grid)+
  span('wire(0, 1, 0, 1, 0,','Q.sort',grid)+
  span("if(o.view === 'cut') wire","// Survey lines",grid));
const projectVolume=new Function('ctx','W','H','S','interactive',
  span('const sX =','const empty =',vol)+span('const edges =','// Survey line +',vol));
for(const mode of ['grid','volume']){
  let samples=0, min=Infinity;
  for(const [w,h] of [[320,240],[860,460],[1280,720]])
  for(const [rx,ry] of [[.48,-.62],[.05,1.4],[1.25,-2.3],[.7,2.9]])
  for(const axis of 'XYZ') for(let v=0;v<=100;v++){
    let n=0;
    function record(x,y){ n++; min=Math.min(min,x-this.lineWidth/2,y-this.lineWidth/2,w-x-this.lineWidth/2,h-y-this.lineWidth/2); }
    const ctx={moveTo:record,lineTo:record,stroke(){},beginPath(){},setLineDash(){}};
    if(mode==='grid') projectGrid(ctx,w,h,{view:'cut',rx,ry,cx:0,cy:0,cz:0,['c'+axis.toLowerCase()]:v/100},{nx:44,ny:16,nz:22,L:32,W:12,D:10});
    else projectVolume(ctx,w,h,{colorPal:'ert4k',rotX:rx,rotY:ry,volSliceZ:1,['volSlice'+axis]:v/100},true);
    assert.equal(n,mode==='volume'&&v===100?24:48);
    assert(min>0);
    samples++;
  }
  console.log(mode,samples,'projection cases, min edge clearance',min.toFixed(2),'px');
}
