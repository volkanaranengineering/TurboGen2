"""turn the rotor in the closed model and list the smallest gaps to the parts that stand still"""
import json,sys,base64,re,numpy as np,fcl
d=json.load(open(sys.argv[1]));D=lambda s,t:np.frombuffer(base64.b64decode(s),t)
ROT=re.compile(r'^(pma_shaft|angle_magnets|angle_ring_rim|magnets|sleeve|coupling|coupling_bolts|core_shaft|impeller|tunnel_shaft|turbine_drum|flange_bolts|stretch_bolts|bearing_nuts|blade\d|.*brg.*(inner|balls|cage))$')
A=[];B=[]
for b in d['bodies']:
    s=d['shapes'][b['shape']];M=np.array(b['matrix'],float).reshape(4,4).T;v=(D(s['positions'],'<f4').reshape(-1,3)@M[:3,:3].T+M[:3,3]).astype(float);f=D(s['indices'],'<u4').reshape(-1,3).astype(int)
    m=fcl.BVHModel();m.beginModel(len(v),len(f));m.addSubModel(v,f);m.endModel();n=re.sub(r'\[.*','',b['id'].split('#')[1]);r=np.hypot(v[:,1],v[:,2])
    (A if ROT.match(n) else B).append((n,v[:,0].min(),v[:,0].max(),r.max(),r.min(),fcl.CollisionObject(m,fcl.Transform())))
g={}
for a in (0,3.3,7.1,11.9,17.3):
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a));T=fcl.Transform(np.array([[1,0,0],[0,c,-s],[0,s,c]]),np.zeros(3))
    for n,x0,x1,R,_,o in A:
        o.setTransform(T)
        for q,y0,y1,_,r0,p in B:
            if x0-2>y1 or y0-2>x1 or 'brg' in n and 'brg' in q: continue
            if g.get((n,q),9)<=0: continue
            g[n,q]=min(g.get((n,q),9),fcl.distance(o,p,fcl.DistanceRequest(),fcl.DistanceResult()))
for k,v in sorted(g.items(),key=lambda t:t[1]):
    if v<.6: print(*k,round(v,3))
