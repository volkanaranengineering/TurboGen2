"""route checker: python3 routes.py systems.json built.json S  -> clearances of lines and boxes, TG200-equivalent mm"""
import json,sys,re,base64,collections,numpy as np,trimesh
from trimesh.proximity import ProximityQuery
SY=json.load(open(sys.argv[1]));S=float(sys.argv[3]);SKIP=set('oil_unit cooler fuel_valves fuel_feed oil_lines oil_sleeves coolant_lines box_struts sensors controller fire_seal_frames'.split())
C=[c for c in SY['components']]
def sdf(c,p):
    ce=np.array(c['centre'])/S;sz=np.array(c['size'])/S;q=p-ce
    if c['shape']=='box': d=np.abs(q)-sz/2
    else:
        a='xyz'.index(c['axis']);r=np.linalg.norm(np.delete(q,a,1),axis=1);d=np.c_[r-sz[0]/2,np.abs(q[:,a])-sz[1]/2]
    return np.linalg.norm(np.maximum(d,0),axis=1)+np.minimum(d.max(1),0)
def dens(P,h=3):
    P=np.array(P,float)/S;o=[]
    for a,b in zip(P,P[1:]):n=max(2,int(np.linalg.norm(b-a)/h)+1);o+=list(a+(b-a)*t for t in np.linspace(0,1,n))
    return np.array(o)
L=[(l['tag'],l['od']/2/S,dens(l['points']),l) for l in SY['lines']]
print('BENDS')
for t,r,p,l in L:
    P=np.array(l['points'])/S;seg=np.linalg.norm(np.diff(P,axis=0),axis=1);n=len(P)
    if n<3: continue
    u=np.diff(P,axis=0)/seg[:,None];tn=[np.tan(np.arccos(np.clip(u[i]@u[i+1],-1,1))/2) for i in range(n-2)]
    b=min(seg[i]/((tn[i-1] if i>0 else 0)+(tn[i] if i<n-2 else 0)) for i in range(n-1))
    if b<3.0*r: print(' ',t,'od',round(2*r,1),'max bend',round(b,1),seg.round(1))
print('ENDS')
for t,r,p,l in L:
    for w,q in(('start',p[0]),('end',p[-1])):
        d=sorted((round(float(sdf(c,q[None])[0]),1),c['tag']) for c in C)[0];print(' ',t,w,q.round(1),d)
print('LINE-COMPONENT <3 mm (excluding ends)')
for t,r,p,l in L:
    for c in C:
        d=sdf(c,p)-r;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        k=(d<3)&(s>r+4)&(s<s[-1]-r-4)
        if k.any():i=np.where(k)[0][np.argmin(d[k])];print(' ',t,c['tag'],round(float(d[i]),1),p[i].round(0))
print('LINE-LINE <3 mm')
for i in range(len(L)):
    for j in range(i):
        D=np.linalg.norm(L[i][2][:,None]-L[j][2][None],axis=2)-L[i][1]-L[j][1]
        if D.min()<3:a,b=np.unravel_index(D.argmin(),D.shape);print(' ',L[i][0],L[j][0],round(D.min(),1),L[i][2][a].round(0))
print('COMPONENT-COMPONENT <3')
for i,c in enumerate(C):
    ce=np.array(c['centre'])/S;sz=np.array(c['size'])/S
    if c['shape']!='box':a='xyz'.index(c['axis']);h=np.full(3,sz[0]);h[a]=sz[1];sz=h
    g=np.stack(np.meshgrid(*[np.linspace(-.5,.5,15)]*3),-1).reshape(-1,3)*sz+ce
    g=g[sdf(c,g)<=.01]
    for d in C:
        if d is not c:
            m=sdf(d,g).min()
            if m<3 and d['tag']>c['tag']:print(' ',c['tag'],d['tag'],round(float(m),1))
b=json.load(open(sys.argv[2]));M=collections.defaultdict(list)
for o in b['bodies']:
    n=re.sub(r'\[.*','',o['id'].split('#')[1])
    if n in SKIP or re.match('blade|vane|magnets|sleeve|winding|stator|.*brg',n):continue
    s=b['shapes'][o['shape']];v=np.frombuffer(base64.b64decode(s['positions']),'<f4').reshape(-1,3);f=np.frombuffer(base64.b64decode(s['indices']),'<u4').reshape(-1,3);T=np.array(o['matrix']).reshape(4,4).T
    M[n].append(trimesh.Trimesh(v@T[:3,:3].T+T[:3,3],f,process=False))
print('ENGINE clearance <4 (lines, not ends) ')
for n,ms in M.items():
    m=trimesh.util.concatenate(ms);lo,hi=m.bounds
    for t,r,p,l in L:
        k=((p>lo-r-5)&(p<hi+r+5)).all(1)
        if not k.any():continue
        q=p[k];d=m.nearest.on_surface(q)[1]-r;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))][k]
        i=d.argmin()
        if d[i]<4:print('  line',t,n,round(d[i],1),q[i].round(0),'END' if min(s[i],1e9)<r+4 or np.linalg.norm(q[i]-p[-1])<r+4 else '')
    vs=np.r_[m.vertices,m.triangles_center]
    for c in C:
        d=sdf(c,vs);
        if d.min()<4:i=d.argmin();print('  COMP',c['tag'],n,round(d[i],1),vs[i].round(0))
