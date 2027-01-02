import numpy as np, base64, json, subprocess
P=[v for v in np.load('w.npz').values()]; d=b''; s=[]
for p in P:
    k=float(np.abs(p).max()/127) or 1e-9
    q=np.clip(np.round(p/k),-127,127).astype(np.int8).ravel(); d+=q.tobytes(); s.append([int(q.size),float('%.6g'%k)])
o=json.dumps(dict(f=int(P[0].shape[1]),s=s,d=base64.b64encode(d).decode())); f='../../index.html'; t=open(f,encoding='utf-8').read()
import re; t,n=re.subn(r'/\*NET_WEIGHTS\*/(null|\{.*?\})(?=, IN = )',lambda m:'/*NET_WEIGHTS*/'+o,t,count=1); print(n,len(o)); open(f,'w',encoding='utf-8').write(t)
