"""Inlet contour from the alternator ring to the impeller eye: normal passage area against eye area, wall radius. TG200 mm.
Both walls are cubic Bezier curves that end axial at the eye, x 394."""
import numpy as np
from math import pi
HUB=[(340,57.8),(355,57.8),(364,22),(394,22)];OUT=[(273,165),(363,165),(354,67),(394,67)];EYE=pi*(67**2-22**2)
def bez(P,n=400):
    t=np.linspace(0,1,n)[:,None];P=np.array(P,float);return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]
def table(xs=(273,285,300,310,320,330,335,340,345,350,355,360,365,370,375,380,385,390,394)):
    h,o=bez(HUB,4000),bez(OUT,4000);return [(x,float(np.interp(x,*h.T)) if x>=340 else None,float(np.interp(x,*o.T))) for x in xs]   # hub ahead of x 340 as in the systems data
def passage(strut=0.):
    """smallest distance from each outer wall point to the hub: (x middle, height, area over eye area less five struts)"""
    e=[(q,22.) for q in np.linspace(394.2,412,60)];h=np.vstack([[(x,57.8) for x in range(300,340)],bez(HUB),e]);o=bez(OUT)
    o=o[o[:,0]>315];d=np.hypot(*(h[:,None]-o[None]).transpose(2,0,1));j=d.argmin(0);H=d[j,range(len(o))]
    return np.c_[(o[:,0]+h[j,0])/2,H,(pi*(o[:,1]+h[j,1])-5*strut)*H/EYE]
if __name__=='__main__':
    for r in table():print(r[0],None if r[1] is None else round(r[1],1),round(r[2],1))
    for t in(0,13):
        p=passage(t);print('strut',t,[(q,round(float(np.interp(q,p[:,0],p[:,1])),1),round(float(np.interp(q,p[:,0],p[:,2])),2)) for q in(330,335,340,345,350,355,360,365,370,380,388)],'min',p[:,2].min().round(2))
