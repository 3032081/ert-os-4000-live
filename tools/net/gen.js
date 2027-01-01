const fs=require('fs');const {FWD,arrayQuads,NET_IN}=require('./core.js');
const seed=+process.argv[2],cnt=+process.argv[3],out=process.argv[4];let st=seed*7919+13;const rnd=()=>{st=(st*1664525+1013904223)>>>0;let t=st^(st>>>15);t=Math.imul(t,0x2c1b3c6d);t^=t>>>12;return ((t>>>0)%1e6)/1e6},U=(a,b)=>a+(b-a)*rnd(),G=()=>Math.sqrt(-2*Math.log(rnd()+1e-9))*Math.cos(6.2832*rnd());
const AR=['full_matrix','dipole','wenner','schlum','gradient','pole_dipole','pole_pole','wenner_beta'],MW=48,H=14;
const fd=fs.openSync(out,'w');let t0=Date.now();
for(let g=0;g<cnt;g++){const N=[12,16,16,20,24][rnd()*5|0];
 const nl=1+(rnd()*3|0),lz=[],lr=[];let z=0;for(let i=0;i<nl;i++){z+=U(.4,3.5);lz.push(z);lr.push(U(1,3.1))}const dip=U(-.05,.05);if(rnd()<.35)lr.fill(lr[0]);
 const blobs=Array.from({length:10},()=>[U(-1,N),U(0,6),U(.4,2.5),G()*U(.01,.09)]),dec=Array.from({length:rnd()*4|0},()=>[U(0,N-1),U(0,.3),U(.12,.4),U(-.6,.6)]);
 const nb=rnd()<.3?0:rnd()<.65?1:2,B=[];for(let i=0;i<nb;i++){const a=U(.4,2.4),b=U(.3,1.5),top=Math.exp(U(Math.log(.25),Math.log(4)));B.push({x:U(1,N-2),z:top+b,a,b,c:rnd()<.55?U(.6,2):-U(.6,1.5),k:rnd()<.5,s:U(.5,1)})}
 const base=(x,z)=>{let k=0;while(k<nl-1&&z>lz[k]+dip*(x-N/2))k++;let l=lr[k];for(const q of blobs)l+=q[3]*Math.exp(-((x-q[0])**2+(z-q[1])**2)/(2*q[2]**2));for(const q of dec)if((x-q[0])**2+(z-q[1])**2<q[2]**2)l+=q[3];return l},ins=(b,x,z)=>{const u=(x-b.x)/b.a,v=(z-b.z)/b.b;return b.k?Math.abs(u)<1&&Math.abs(v)<1:u*u+v*v<1},L=(x,z)=>{let l=base(x,z);for(const b of B)if(ins(b,x,z))l=Math.max(.3,Math.min(5,l+b.c));return l};
 const V=FWD.potentials((x,z)=>10**L(x,z),N,2);
 const arrs=[...AR].sort(()=>rnd()-.5).slice(0,4);arrs.forEach((ar,ai)=>{const Q=arrayQuads(ar,N),ns=U(.01,.07),direct=ai===3,lim=rnd()<.5?99:U(2,5);
  const R=[];for(const q of Q){if(q.z>lim||rnd()<.02)continue;let r;if(direct)r=10**L(q.x,q.z);else{let u=0,k=0;for(const [s,c,p] of [[1,q.a,q.m],[-1,q.b,q.m],[-1,q.a,q.n],[1,q.b,q.n]])if(c&&p){u+=s*V(c,p);k+=s/Math.abs(c-p)}r=2*Math.PI*u/k}r*=1+G()*ns;if(rnd()<.004)r*=Math.exp(G());R.push([q.x,q.z,r])}
  const I=NET_IN(R,N),W=I.W,o=new Float32Array(6*H*MW);for(let c=0;c<4;c++)for(let j=0;j<H;j++)for(let i=0;i<W;i++)o[(c*H+j)*MW+i]=I.X[(c*H+j)*W+i];
  for(let j=0;j<H;j++)for(let i=0;i<W;i++){const x=(i+.5)/2,z=.3*1.3**j;for(const b of B)if(ins(b,x,z))o[((b.c>0?4:5)*H+j)*MW+i]=1}
  fs.writeSync(fd,Buffer.from(o.buffer));});
 if(g%200===0)console.log(g,((Date.now()-t0)/1000).toFixed(0)+'s');}
console.log('done',(Date.now()-t0)/1000);
