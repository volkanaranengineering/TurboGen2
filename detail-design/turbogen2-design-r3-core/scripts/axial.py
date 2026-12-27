"""Axial movement of the rotor against the case at the rear bearing, TG200 (positive = rotor aft). Temperatures, time constants and scatter are assumptions; -0.2 mm is centrifugal shortening."""
import numpy as np
# (length, alpha 1e-6, T hot C, time constant s) for rotor and case, x 351-872
rot=[(39,12,90,120),(100,9.2,150,90),(161,12.5,230,60),(172,14.0,480,150),(49,13.5,250,150)]
cas=[(43,22.5,40,60),(56,9.2,130,60),(240,13,240,40),(140,13.8,430,40),(42,13.8,430,50)]
g=lambda s,t,on:sum(L*a*1e-6*(T-15)*((1-np.exp(-t/q)) if on else np.exp(-t/q)) for L,a,T,q in s)
rng=np.random.default_rng(1);t=np.linspace(0,900,300);R=[]
for i in range(4000):
    f=lambda s:[(L,a*rng.normal(1,.02),15+(T-15)*rng.normal(1,.12),q*rng.lognormal(0,.3)) for L,a,T,q in s]
    r,c=f(rot),f(cas);up=g(r,t,1)-g(c,t,1);dn=g(r,t,0)-g(c,t,0);R.append((up[-1]-.2,min(up.min()-.2,dn.min()),max(up.max(),dn.max())))
print('steady pct',np.percentile(np.array(R)[:,0],[2.5,50,97.5]).round(2),'min',np.percentile(np.array(R)[:,1],[2.5,50]).round(2),'max',np.percentile(np.array(R)[:,2],[50,97.5]).round(2))
print('rotor',g(rot,1e9,1),'case',g(cas,1e9,1))
