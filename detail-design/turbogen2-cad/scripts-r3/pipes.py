"""gap between every pair of pipes, also inside one system. python3 pipes.py AS_DRAWN.json [LIMIT]
Centre lines with rounded corners, sleeves included aft of x 832. Joined pipes (a shared end point) are skipped near the joint."""
import json,sys,numpy as np
d=json.load(open(sys.argv[1]));lim=float(sys.argv[2]) if len(sys.argv)>2 else 5
SL={'vent_core_aft':16.6,'buffer_air_aft':10.6,'oil_feed_core_aft':12.6,'oil_scavenge_core_aft':16.6}
def pts(l):
    P=[np.array(p,float) for p in l['points']];o=[]
    B=[P[0]]                                        # round the corners at 1.6 pipe diameters, as drawn
    for a,b,c in zip(P,P[1:],P[2:]):
        u,v=(a-b),(c-b);lu,lv=np.linalg.norm(u),np.linalg.norm(v);u,v=u/lu,v/lv;t=min(1.6*l['od']*np.tan((np.pi-np.arccos(np.clip(u@v,-1,1)))/2),.48*min(lu,lv));A,C=b+u*t,b+v*t
        B+=[(1-s)**2*A+2*s*(1-s)*b+s*s*C for s in np.linspace(0,1,9)]
    P=B+[P[-1]]
    for a,b in zip(P,P[1:]):
        if np.linalg.norm(b-a)<1e-6:continue
        m=max(2,int(np.linalg.norm(b-a)/.5));o+=[a+(b-a)*t for t in np.linspace(0,1,m)]
    q=np.array(o);r=np.full(len(q),l['od']/2)
    if l['tag'] in SL:r[q[:,0]>832]=SL[l['tag']]/2
    if l['tag'] in('oil_feed_core_aft','oil_scavenge_core_aft'):r[q[:,0]<=832]=l['od']/2+1.7;r[q[:,0]<496]=l['od']/2
    return q,r
L=[(l['tag'],l['points'],*pts(l)) for l in d['lines']];n=0
from scipy.spatial import cKDTree
for i,(ta,pa,qa,ra) in enumerate(L):
    for tb,pb,qb,rb in L[i+1:]:
        J=[np.array(p) for p,Q in ((pa[0],qb),(pa[-1],qb),(pb[0],qa),(pb[-1],qa)) if np.min(np.linalg.norm(Q-np.array(p),axis=1))<1.5]
        ka=np.ones(len(qa),bool)
        for j in J:ka&=np.linalg.norm(qa-j,axis=1)>25
        if not ka.any():continue
        qq,rr=qa[ka],ra[ka];D=np.linalg.norm(qq[:,None]-qb[None],axis=2) if len(qq)*len(qb)<9e6 else None
        if D is None:
            g=min(float((np.linalg.norm(qq[k:k+500,None]-qb[None],axis=2)-rr[k:k+500,None]-rb[None]).min()) for k in range(0,len(qq),500));at=None
        else:G=D-rr[:,None]-rb[None];k=np.unravel_index(G.argmin(),G.shape);g=float(G[k]);at=qq[k[0]].round(1).tolist()
        n+=1
        if g<lim:print(f'{ta} | {tb}: {g:.1f} mm at {at}'+(' (joined pipes)' if J else ''))
print(n,'pairs checked')
