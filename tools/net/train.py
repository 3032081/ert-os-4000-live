import numpy as np, time, sys, json
H,W=14,48; C=6
def load(fs): return np.concatenate([np.fromfile(f,np.float32).reshape(-1,C,H,W) for f in fs]).astype(np.float32).transpose(0,2,3,1)
D=load(['a.bin','b.bin']); T=load(['v1.bin','v2.bin']); print(D.shape,T.shape,D[...,4].mean(),D[...,5].mean(),flush=True)
rng=np.random.default_rng(1); F=18; L=[(4,F,1),(F,F,2),(F,F,4),(F,F,1),(F,F,2)]
P=[]; 
for a,b,d in L: P+=[rng.normal(0,np.sqrt(2/(9*a))*(1 if a==4 else .6),(9*a,b)).astype(np.float32),np.zeros(b,np.float32)]
P+=[rng.normal(0,.1,(F,2)).astype(np.float32),np.array([-3,-3],np.float32)]
def cols(X,d):
    B,h,w,c=X.shape; Z=np.zeros((B,h+2*1,w+2*d,c),np.float32); Z[:,1:-1,d:-d]=X
    return np.concatenate([Z[:,1+j:1+j+h,d+i*d:d+i*d+w] for j in(-1,0,1) for i in(-1,0,1)],-1)   # dilation along the line only
def uncols(G,d,c):
    B,h,w,_=G.shape; Z=np.zeros((B,h+2,w+2*d,c),np.float32); k=0
    for j in(-1,0,1):
        for i in(-1,0,1): Z[:,1+j:1+j+h,d+i*d:d+i*d+w]+=G[...,k*c:(k+1)*c]; k+=1
    return Z[:,1:-1,d:-d]
def fwd(X,keep=False):
    S=[]; A=X
    for n,(a,b,d) in enumerate(L):
        K=cols(A,d); Y=K@P[2*n]+P[2*n+1]; R=np.maximum(Y,0); O=R+A if a==b else R
        if keep: S.append((K,Y>0)); 
        A=O
    return 1/(1+np.exp(-np.clip(A@P[-2]+P[-1],-30,30))),A,S
def run(X): return np.concatenate([fwd(X[i:i+256])[0] for i in range(0,len(X),256)])
m=[np.zeros_like(p) for p in P]; v=[np.zeros_like(p) for p in P]; t=0
def score(Tp):
    Y=T[...,4:]; M=T[...,2:3]>.15; q=Tp*M; out=[]
    for c in(0,1):
        y=Y[...,c]*M[...,0]; has=y.sum((1,2))>=3; 
        hit=np.array([(q[i,...,c][y[i]>0].max() if has[i] else 0) for i in range(len(q))]); emp=T[...,4:].sum((1,2,3))==0; fa=q[emp][...,c].max((1,2))
        out.append((round(float((hit[has]>.5).mean()),3),round(float((fa>.5).mean()),3)))
    return out
EP=int(sys.argv[1]); BS=96; steps=EP*(len(D)//BS); t0=time.time()
for ep in range(EP):
    I=rng.permutation(len(D)); tl=0
    for s in range(len(D)//BS):
        B=D[I[s*BS:(s+1)*BS]]; 
        X=B[...,:4]; Y=B[...,4:]; wgt=.05+B[...,2:3]
        # mirror along the line (fields of different width stay left aligned: only whole width ones would be exact, so mirror inputs and truth together)
        if rng.random()<.5: X=X[:,:,::-1]; Y=Y[:,:,::-1]; wgt=wgt[:,:,::-1]
        p,A,S=fwd(X,True); g=(p-Y)*wgt/wgt.sum()*2; tl+=float(-(wgt*(Y*np.log(p+1e-7)+(1-Y)*np.log(1-p+1e-7))).sum()/wgt.sum())
        Gs=[None]*len(P); Gs[-2]=np.tensordot(A,g,((0,1,2),(0,1,2))); Gs[-1]=g.sum((0,1,2)); dA=g@P[-2].T
        for n in range(len(L)-1,-1,-1):
            a,b,d=L[n]; K,act=S[n]; dy=dA*act; Gs[2*n]=K.reshape(-1,K.shape[-1]).T@dy.reshape(-1,b); Gs[2*n+1]=dy.sum((0,1,2)); 
            if n: dX=uncols(dy@P[2*n].T,d,a); dA=dX+dA if a==b else dX
        t+=1; lr=3e-3*min(1,t/200)*(.5+.5*np.cos(np.pi*t/steps))+2e-5
        for k in range(len(P)):
            m[k]=.9*m[k]+.1*Gs[k]; v[k]=.999*v[k]+.001*Gs[k]**2; P[k]-=lr*(m[k]/(1-.9**t)/(np.sqrt(v[k]/(1-.999**t))+1e-8)+(1e-4*P[k] if P[k].ndim>1 else 0))
    print(ep,round(tl/(len(D)//BS),4),score(run(T[...,:4])),round(time.time()-t0),flush=True); np.savez('w.npz',*P)
