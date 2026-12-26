# Which way of measuring with 16 electrodes sees the ground best? Linearised 2D ground, a = 2 m, 100 ohm-m, same noise model for all.
import numpy as np, itertools
rng=np.random.default_rng(3);n=16;a=2.0;rho=100.;xe=np.arange(n)*a
# rank facts
P=list(itertools.combinations(range(n),2));ix={p:k for k,p in enumerate(P)}
def four(i,j,k,l): # transfer resistance as a mix of pole-pole values M
    r=np.zeros(len(P))
    for (p,q),s in (((i,k),1),((j,k),-1),((i,l),-1),((j,l),1)): r[ix[tuple(sorted((p,q)))]]+=s
    return r
allq=np.array([four(i,j,k,l) for i,j in P for k,l in P if len({i,j,k,l})==4]);print('independent contact-free numbers:',np.linalg.matrix_rank(allq),'= N(N-3)/2 =',n*(n-3)//2)
# pole-pole sensitivity to log-resistivity of each cell (3D current, 2D ground)
xc=np.linspace(-3,33,37);zc=np.linspace(.5,14.5,15);dx=1.;dz=1.;y=np.sinh(np.linspace(-5,5,61))*.8;dy=np.gradient(y)
X,Z,Y=np.meshgrid(xc,zc,y,indexing='ij');g=[]
for x0 in xe:
    r3=((X-x0)**2+Y**2+Z**2)**1.5;g.append(np.stack([(X-x0)/r3,Y/r3,Z/r3]))
J=np.zeros((len(P),X.shape[0]*X.shape[1]))
for (p,q),k in ix.items(): J[k]=(((g[p]*g[q]).sum(0)*dy).sum(-1)*dx*dz*rho/(4*np.pi**2)).ravel()
M0=np.array([rho/(2*np.pi*abs(xe[p]-xe[q])) for p,q in P])
print('sum of sensitivity / M0 (should be near 1):',np.round((J.sum(1)/M0)[[0,3,8]],2))
# noise: voltage floor 50 uV at 30 mA plus 0.3 %; two-electrode reading: contact repeats to 0.2 % of 2x500 ohm
I=.03;fl=50e-6/I
def data(inj):
    R=[]
    for i,j in inj:
        o=[k for k in range(n) if k not in(i,j)]; R+= [four(i,j,o[t],o[t+1]) for t in range(len(o)-1)]
    return np.array(R)
def solve(A,sd,m,lam=1.):
    d=A@(J@m)+sd*rng.standard_normal(len(sd));G=(A@J)/sd[:,None]
    nx,nz=len(xc),len(zc);D=[]
    for i in range(nx):
        for k in range(nz):
            for u,v in((i+1,k),(i,k+1)):
                if u<nx and v<nz: r=np.zeros(nx*nz);r[i*nz+k]=1;r[u*nz+v]=-1;D.append(r)
    D=np.array(D);best=None
    for lam in np.logspace(-2,3,14):
        x=np.linalg.solve(G.T@G+lam*(D.T@D)+1e-6*np.eye(nx*nz),G.T@(d/sd));chi=np.mean((G@x-d/sd)**2)
        if best is None or chi<=1.05 or lam<=.011 : best=(lam,x,chi) if (best is None or chi<=1.05) else best
    return best
XX,ZZ=np.meshgrid(xc,zc,indexing='ij')
def body(x0,z0,s,v): return (v*((abs(XX-x0)<=s)&(abs(ZZ-z0)<=s))).ravel()
tests={'void 3 m deep':body(15,3,1.6,1.),'void 6 m deep':body(15,6,2.1,1.),'two bodies 3 m':body(9,3,1.6,1.)+body(21,3,1.6,-1.)}
sd4=lambda A:np.sqrt(fl**2+(.003*abs(A@M0))**2)
greedy=[];K=[];cand=list(P);A0=(1e-3)*np.eye(J.shape[1])
def info(inj):
    A=data(inj);G=(A@J)/sd4(A)[:,None];return np.linalg.slogdet(np.eye(len(A))+G@G.T*.05)[1]
for _ in range(30): b=max((p for p in cand if p not in greedy),key=lambda p:info(greedy+[p]));greedy.append(b)
two=np.zeros((120,120+n))
sets={'neighbours, 15 injections':[(i,i+1) for i in range(15)],'our order, 15 injections':greedy[:15],'our order, 30 injections':greedy,'all 120 injections':P}
print('our order:',[(i+1,j+1) for i,j in greedy])
w=np.exp(-ZZ/8).ravel()
def score(m,x): return np.corrcoef(m*w,x*w)[0,1]
for t,m in tests.items():
    # two-electrode: project the 16 earthing values out
    B=np.zeros((120,n))
    for (p,q),k in ix.items():B[k,p]=B[k,q]=1
    U=np.linalg.svd(B)[0][:,n:];A=-2*U.T;sd=np.full(len(A),.002*1000);print('%-16s'%t,'two electrodes, same wires: %.2f'%np.mean([score(m,solve(A,sd,m)[1]) for _ in range(3)]),end=' | ')
    for s,inj in sets.items(): A=data(inj);print(s+': %.2f'%np.mean([score(m,solve(A,sd4(A),m)[1]) for _ in range(3)]),end=' | ')
    print()
for s,inj in sets.items():
    A=data(inj);print(s,'readings',len(A),'rank',np.linalg.matrix_rank(A),'median signal at 30 mA mV %.2f'%(1000*I*np.median(abs(A@M0))),'smallest %.3f'%(1000*I*np.min(abs(A@M0))))
import json
m=tests['void 3 m deep'];B=np.zeros((120,n))
for (p,q),k in ix.items():B[k,p]=B[k,q]=1
U=np.linalg.svd(B)[0][:,n:];A2=-2*U.T;o={'true':m,'two':solve(A2,np.full(len(A2),2.),m)[1]}
A=data(greedy[:15]);o['ours']=solve(A,sd4(A),m)[1]
json.dump({k:np.round(v.reshape(len(xc),len(zc)),3).tolist() for k,v in o.items()},open('rec.json','w'))
# 15 injections must reach every electrode and give all 104 numbers: replace the last ones by what is missing
best=None
for d in itertools.combinations(greedy[:15],2):
    base=[p for p in greedy[:15] if p not in d]
    for e in itertools.combinations([p for p in greedy[15:30]],2):
        r=np.linalg.matrix_rank(data(base+list(e)))
        if r==104: best=base+list(e);break
    if best:break
if best:
    A=data(best);print('15 with all 104:',[(i+1,j+1) for i,j in best],'min mV %.2f median %.2f'%(1000*I*np.min(abs(A@M0)),1000*I*np.median(abs(A@M0))));print({t:round(float(np.mean([score(v,solve(A,sd4(A),v)[1]) for _ in range(3)])),2) for t,v in tests.items()})
    A=allq;print('repeatability check pairs (reciprocal):',195-104)
