# gaps of the hot and high-voltage routes to other pipes; run from this folder
import sys;sys.path.insert(0,'.')
import export as X,numpy as np,systems as Y
from scipy.spatial import cKDTree
for k in(200,400):
    s=np.sqrt(k/200);C=X.place(k);L=[(q['tag'],X.sample(np.array(X.pts(q,k),float)*s,1.),q['od']/2) for q in Y.L]
    if L is None:print([n for n in dir(Y) if n[0]!='_']);break
    W=('anti_ice_feed','coolant_pump_to_rectifier','ignition_lead_1','ignition_lead_2','p2_tube_b','coolant_brake_to_alternator')
    for i,(t,P,r) in enumerate(L):
        for u,Q,r2 in L[i+1:]:
            if t in W or u in W:
                g=cKDTree(Q).query(P)[0].min()-(r+r2)*s
                if g<(10 if 'anti' in t+u else 5):print(k,t,u,round(g,1),(P[cKDTree(Q).query(P)[0].argmin()]/s).round())
        if t in W:
            for q in C:
                g=X.dist_box(P,q).min()-r*s
                if g<5:print(k,t,'BOX',q['tag'],round(g,1))
