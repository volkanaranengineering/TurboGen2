import json,sys,base64,numpy as np,trimesh,fcl
d=json.load(open(sys.argv[1]));D=lambda s,t:np.frombuffer(base64.b64decode(s),t)
S={k:(D(s['positions'],'<f4').reshape(-1,3).astype(float),D(s['indices'],'<u4').reshape(-1,3).astype(int)) for k,s in d['shapes'].items()}
def mk(v,f):
    m=fcl.BVHModel();m.beginModel(len(v),len(f));m.addSubModel(v,f);m.endModel();return fcl.CollisionObject(m,fcl.Transform())
B=[]
for b in d['bodies']:
    M=np.array(b['matrix'],float).reshape(4,4).T;v,f=S[b['shape']];v=v@M[:3,:3].T+M[:3,3];B.append((b['id'].split('#')[1],v,f))
for n in sys.argv[2:]:
    for name,v,f in B:
        if name!=n:continue
        for c in trimesh.Trimesh(v,f,process=True).split(only_watertight=False):
            o=mk(np.array(c.vertices),np.array(c.faces));lo,hi=c.bounds;r=[]
            for m,w,g in B:
                if m==n or (w.max(0)<lo-1).any() or (w.min(0)>hi+1).any():continue
                x=fcl.distance(o,mk(w,g),fcl.DistanceRequest(),fcl.DistanceResult())
                if x<.3:r.append((m,round(max(x,0),2)))
            if len(r)<2:print(n,c.centroid.round(),r)
