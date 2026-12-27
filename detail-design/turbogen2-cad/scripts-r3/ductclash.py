import sys;sys.path.insert(0,'/home/user/mfg')
from geo import *
def pts(L):
    out=[]
    for P,I in L:
        T=P[I];e=np.linalg.norm(np.stack([T[:,1]-T[:,0],T[:,2]-T[:,0],T[:,2]-T[:,1]]),axis=2).max(0);k=np.clip(np.ceil(e/3),1,60).astype(int)
        for m in np.unique(k):
            t=T[k==m]
            for i in range(m+1):
                for j in range(m+1-i): out.append((t[:,0]*(m-i-j)+t[:,1]*i+t[:,2]*j)/m)
    return np.vstack(out)
S=float(sys.argv[2]) if len(sys.argv)>2 else 1
c=load(sys.argv[1]);R={'right-y':((-60,259),(-265,-190),(-150,180)),'left+y':((-60,259),(190,265),(-150,180)),'plenum':((259,338),(-190,190),(-172,205))}
for r,b in R.items():
    print('==',r)
    for n,L in c.items():
        p=pts(L)/S;q=np.all([(p[:,i]>b[i][0]-1)&(p[:,i]<b[i][1]+1) for i in range(3)],0)
        if r=='plenum': q&=np.hypot(p[:,1],p[:,2])>98
        if q.any(): a=p[q];print('  ',n,' '.join(f'{x:.0f}:{y:.0f}' for x,y in zip(a.min(0),a.max(0))))
