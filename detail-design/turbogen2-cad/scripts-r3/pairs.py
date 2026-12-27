"""smallest gap between two groups of parts: python3 pairs.py built.json 'REGEX A' 'REGEX B' ..."""
import json,sys,base64,re,numpy as np,fcl
d=json.load(open(sys.argv[1]));D=lambda s,t:np.frombuffer(base64.b64decode(s),t);B=[]
for b in d['bodies']:
    n=b['id'].split('#')[1];s=d['shapes'][b['shape']];M=np.array(b['matrix'],float).reshape(4,4).T;v=(D(s['positions'],'<f4').reshape(-1,3)@M[:3,:3].T+M[:3,3]).astype(float);f=D(s['indices'],'<u4').reshape(-1,3).astype(int)
    m=fcl.BVHModel();m.beginModel(len(v),len(f));m.addSubModel(v,f);m.endModel();B.append((re.sub(r'\[.*','',n),fcl.CollisionObject(m,fcl.Transform())))
a=sys.argv[2:]
for x,y in zip(a[::2],a[1::2]):
    r=sorted((fcl.distance(p,q,fcl.DistanceRequest(),fcl.DistanceResult()),n,m) for n,p in B if re.match(f'({x})$',n) for m,q in B if re.match(f'({y})$',m))
    best={}
    for g,n,m in r: best.setdefault(n,(round(g,1),m))
    print(x,'|',y);print('   ',best)
