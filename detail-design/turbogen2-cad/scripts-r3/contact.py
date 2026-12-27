import json,sys,base64,numpy as np,trimesh,fcl,re,itertools,collections
d=json.load(open(sys.argv[1])); D=lambda s,t:np.frombuffer(base64.b64decode(s),t)
S={k:(D(s['positions'],'<f4').reshape(-1,3).astype(float),D(s['indices'],'<u4').reshape(-1,3).astype(int)) for k,s in d['shapes'].items()}
B=[]
for b in d['bodies']:
    M=np.array(b['matrix'],float).reshape(4,4).T; v,f=S[b['shape']]; v=v@M[:3,:3].T+M[:3,3]
    m=fcl.BVHModel(); m.beginModel(len(v),len(f)); m.addSubModel(v,f); m.endModel()
    B.append((b['id'].split('#')[1],v.min(0),v.max(0),fcl.CollisionObject(m,fcl.Transform()),b['grams']))
g=collections.defaultdict(lambda:9e9); G=lambda n:re.sub(r'\[.*','',n)
for a,b in itertools.combinations(B,2):
    if ((a[1]-3>b[2])|(b[1]-3>a[2])).any(): continue
    k=tuple(sorted((G(a[0]),G(b[0]))))
    if g[k]<=0: continue
    r=fcl.DistanceResult(); x=fcl.distance(a[3],b[3],fcl.DistanceRequest(),r); g[k]=min(g[k],max(x,0))
json.dump([[*k,v] for k,v in g.items()],open(sys.argv[2],'w'))
names=sorted({G(b[0]) for b in B}); par={n:n for n in names}
def f(n):
    while par[n]!=n:n=par[n]
    return n
for (a,b),v in g.items():
    if v<(.09 if "400" in sys.argv[1] else .06): par[f(a)]=f(b)
c=collections.defaultdict(list)
for n in names:c[f(n)].append(n)
print('GROUPS (gap<0.06)');[print(len(x),x) for x in c.values()]
print('kg',sum(b[4] for b in B)/1000); 
m=collections.Counter()
for b in B:m[G(b[0])]+=b[4]
print({k:round(v/1000,2) for k,v in m.most_common()})
print('near');[print(a,b,round(v,2)) for (a,b),v in sorted(g.items(),key=lambda q:q[1]) if .06<=v<2.5]
