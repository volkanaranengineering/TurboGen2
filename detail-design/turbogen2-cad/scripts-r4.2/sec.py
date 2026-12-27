"""section through built.json in the plane at a clock angle; sec.py built.json clock x0 x1 r0 r1 out.png"""
import json,sys,base64,re,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
d=json.load(open(sys.argv[1])); f=np.radians(float(sys.argv[2])); X=[float(q) for q in sys.argv[3:7]]; D=lambda s,t:np.frombuffer(base64.b64decode(s),t)
n=np.array([0,-np.sin(f),np.cos(f)]); e=np.array([0,np.cos(f),np.sin(f)]); fig,ax=plt.subplots(figsize=(16,16*(X[3]-X[2])/(X[1]-X[0])+.5)); cm=plt.cm.tab20
for k,b in enumerate(d['bodies']):
    s=d['shapes'][b['shape']];M=np.array(b['matrix'],float).reshape(4,4).T;v=D(s['positions'],'<f4').reshape(-1,3)@M[:3,:3].T+M[:3,3];t=D(s['indices'],'<u4').reshape(-1,3)
    h=v@n+1e-5; T=t[(np.sign(h[t]).min(1)!=np.sign(h[t]).max(1))]
    if not len(T): continue
    S=[]
    for tri in T:
        p=[]
        for i in range(3):
            a,c=tri[i],tri[(i+1)%3]
            if h[a]*h[c]<0: q=v[a]+(v[c]-v[a])*h[a]/(h[a]-h[c]); p.append((q[0],q@e))
        if len(p)==2: S.append(p)
    S=np.array(S)
    if not len(S): continue
    q=S.reshape(-1,2); ok=(q[:,0]>X[0])&(q[:,0]<X[1])&(q[:,1]>X[2])&(q[:,1]<X[3])
    if not ok.any(): continue
    nm=re.sub(r'\[.*','',b['id'].split('#')[1]); ax.add_collection(LineCollection(S,colors=[cm(k%20)],lw=1.3)); c=q[ok].mean(0); ax.text(*c,nm,fontsize=7,ha='center',color=cm(k%20))
ax.set_xlim(X[0],X[1]);ax.set_ylim(X[2],X[3]);ax.set_aspect('equal');fig.tight_layout();fig.savefig(sys.argv[7],dpi=80)
