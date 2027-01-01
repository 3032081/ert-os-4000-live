import numpy as np, re
import sys; sys.argv=['x','0']; exec(open('train.py').read().split("m=[np.zeros")[0].replace("D=load(['a.bin','b.bin']);","D=load(['v1.bin']);"))
P[:]=[v for v in np.load('w.npz').values()]; Q=run(T[...,:4]); M=T[...,2]>.12
# object level: for each sample/sign: best prob in truth; and components outside truth = false
from scipy.ndimage import label, binary_dilation
res={}; cal=[]
for name,S in (('net',Q),):
    for c,sg in ((0,1),(1,-1)):
        det=[];fa=0;n=0;comp=[]
        for i in range(len(T)):
            y=(T[i,...,4+c]>0)&M[i]; p=Q[i,...,c]*M[i]
            if y.sum()>=3: det.append(p[y].max()>=.5)
            lb,k=label(p>=.5)
            for q in range(1,k+1):
                r=lb==q
                if r.sum()<2: continue
                tr=bool((r&binary_dilation(y)).any()); comp.append(tr); cal.append((p[r].max(),tr))
            n+=1
        # simple rule: value against row middle >= .3 (twice)
        sd=[];sc=[]
        for i in range(len(T)):
            y=(T[i,...,4+c]>0)&M[i]; p=(T[i,...,1]*sg>=.301)&M[i]
            if y.sum()>=3: sd.append(p[y].any())
            lb,k=label(p)
            for q in range(1,k+1):
                r=lb==q
                if r.sum()>=2: sc.append(bool((r&binary_dilation(y)).any()))
        print('high' if sg>0 else 'low','bodies',len(det),'net found %.2f'%np.mean(det),'marks true %.2f (%d)'%(np.mean(comp),len(comp)),'| rule x2 found %.2f'%np.mean(sd),'marks true %.2f (%d)'%(np.mean(sc),len(sc)))
cal=np.array(cal,float)
for a,b in ((.5,.6),(.6,.7),(.7,.8),(.8,.9),(.9,1.01)):
    z=cal[(cal[:,0]>=a)&(cal[:,0]<b)]; print('p %.1f-%.1f'%(a,b),len(z),'true %.2f'%z[:,1].mean())
