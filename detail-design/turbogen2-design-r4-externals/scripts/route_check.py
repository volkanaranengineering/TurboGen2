"""gaps of every pipe, loom and box of the TG200 to each other and to the engine"""
import numpy as np,systems as Y,externals as X
from export import surface,dist_box,sample
P=lambda l:sample([tuple(map(float,p)) for p in l['points']],2.)
NAME=[((545,860),(1,300),(-75,75)),((545,860),(-300,-1),(-75,75)),((545,860),(-85,85),(180,400))]
arms=lambda Q,r:min(float(np.where((abs(Q[:,0]-xm)<6+r)&(abs(Q[:,1]*n[1]-Q[:,2]*n[0]).__lt__(19+r))&((Q[:,1]*n[0]+Q[:,2]*n[1])>(180 if xm==252 else 140)-r)&((Q[:,1]*n[0]+Q[:,2]*n[1])<292+r),-1,1).min()) for xm in(252,843) for n in((.6906,-.7233),(-.6906,-.7233)))
def body(Q):
    """radius of the engine outside at each point; x outside the engine gives 0"""
    x=Q[:,0];c=np.degrees(np.arctan2(Q[:,2],Q[:,1]))%360
    r=np.select([x<-42,x<-35,x<244,x<=260,x<360,x<=373,x<428,x<=468,x<=490,x<=492,x<898,x<=900],[0,177,166.7,179,166.7,181,187,190.4,187.5,237,202,0],0)
    for f in(54,126,198,270,342):r=np.where((x>14)&(x<246)&(abs((c-f+180)%360-180)<8),np.maximum(r,168.2),r)
    return r
def check(lim=5,verbose=1):
    L=X.lines(Y);B=X.comps(Y)+[dict(X.RECT,shape='box',axis=None)];W=[(q['tag'],P(q),q['od']/2) for q in L];bad=[]
    ends=lambda Q:(Q[0],Q[-1])
    for i,(t,Q,r) in enumerate(W):
        far=np.min([np.linalg.norm(Q-e,axis=1) for e in ends(Q)],0)>r+8
        for b in B:
            d=dist_box(Q,b)-r
            if far.any() and d[far].min()<lim:bad.append((t,'BOX '+b['tag'],round(float(d[far].min()),1),Q[far][d[far].argmin()].round().tolist()))
        rad=np.hypot(Q[:,1],Q[:,2])-r-body(Q);k=np.where(far,rad,99).argmin()
        if far[k] and rad[k]<3:bad.append((t,'ENGINE',round(float(rad[k]),1),Q[k].round().tolist()))
        if arms(Q,r+3)<0:bad.append((t,'MOUNT ARM'))
        for a,b_,c in NAME:
            if ((Q[:,0]>a[0])&(Q[:,0]<a[1])&(Q[:,1]>b_[0]-r)&(Q[:,1]<b_[1]+r)&(Q[:,2]>c[0]-r)&(Q[:,2]<c[1]+r)).any():bad.append((t,'NAME AREA'))
        dk=(Q[:,0]>-20-r)&(Q[:,0]<470+r)&(abs(Q[:,1])<160+r)&(Q[:,2]>197-r)&(Q[:,2]<np.where(Q[:,0]>280,208,200)+r)
        if dk.any():bad.append((t,'DECK SHEET',Q[dk][0].round().tolist()))
        bm=(Q[:,0]>-24-r)&(Q[:,0]<470+r)&(abs(abs(Q[:,1])-142)<12+r)&(Q[:,2]>162-r)&(Q[:,2]<198+r)
        if bm.any():bad.append((t,'DECK BEAM',Q[bm][0].round().tolist()))
        for u,S,q in W[i+1:]:
            D=np.linalg.norm(Q[:,None]-S[None],axis=2);J=[p for p,o in((Q[0],S),(Q[-1],S),(S[0],Q),(S[-1],Q)) if np.linalg.norm(o-p,axis=1).min()<3]
            for p in J:D[np.linalg.norm(Q-p,axis=1)<28]=99
            g=D.min()-r-q;k=np.unravel_index(D.argmin(),D.shape)
            need=10 if any('anti_ice' in z or 'bleed' in z for z in(t,u)) else lim
            if g<need:bad.append((t,u,round(float(g),1),Q[k[0]].round().tolist()))
    for i,a in enumerate(B):
        S=surface(a);rad=np.hypot(S[:,1],S[:,2])-body(S)
        if rad.min()<3 and a['tag'] not in('radiator',):bad.append(('BOX',a['tag'],'ENGINE',round(float(rad.min()),1)))
        if arms(S,2)<0:bad.append(('BOX',a['tag'],'MOUNT ARM'))
        for b in B[i+1:]:
            d=min(dist_box(S,b).min(),dist_box(surface(b),a).min())
            if d<4:bad.append(('BOX',a['tag'],b['tag'],round(float(d),1)))
    if verbose:[print(*b) for b in bad];print(len(bad),'to look at')
    return bad
def length(L):return {q['tag']:round(float(sum(np.linalg.norm(np.subtract(a,b)) for a,b in zip(q['points'],q['points'][1:])))) for q in L}
if __name__=='__main__':
    check();a=length(Y.L);b=length(X.lines(Y))
    S=lambda d,f:sum(v for k,v in d.items() if f(k));pipe=lambda k:not k.startswith(('ignition','harness','main_h'))
    print('pipes',S(a,pipe),'->',S(b,pipe));[print(k,a.get(k),b.get(k)) for k in sorted(set(a)|set(b)) if a.get(k)!=b.get(k)]
