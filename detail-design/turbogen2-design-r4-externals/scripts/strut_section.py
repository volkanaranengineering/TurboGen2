# hand check of the five inlet struts with the real tapered section; formulas from the rotor thread's struts.py
import sys;sys.path[:0]=['.',str(__import__('pathlib').Path(__file__).resolve().parents[2]/'turbogen2-design-r3-core/scripts')]
import numpy as np
from math import *
import inlet
E,G=71e9,27e9
def sec(x0,holes):
    x=np.linspace(x0,355,4001);t=np.array([inlet.solid(v) for v in x])
    for xc,a,b in holes:  # a half length along x, b half width
        m=abs(x-xc)<a;t2=np.where(m,2*b*np.sqrt(np.clip(1-((x-xc)/a)**2,0,1)),0);I0=t2**3/12;t=np.stack([t,t2]) if 0 else t;H=(t2,I0)
        yield x,t,H
def props(x0,holes):
    x=np.linspace(x0,355,4001);t=np.array([inlet.solid(v) for v in x]);n=t.copy();It=t**3/12
    for xc,a,b in holes:
        w=2*b*np.sqrt(np.clip(1-((x-xc)/a)**2,0,1));n=n-w;It=It-w**3/12
    f=lambda y:np.trapezoid(y,x);A=f(n);c=f(n*x)/A;return A*1e-6,f(It)*1e-12,f(n*(x-c)**2)*1e-12,max(355-c,c-x0)*1e-3,t.max()*1e-3
def check(s,P,F=10e3,g=6.,malt=26.,arm=.217,torque=420.):
    A,It,Ia,ya,t=P;A*=s*s;It*=s**4;Ia*=s**4;ya*=s;t*=s;L=(.1598-.057)*s;r=.057*s
    def b(I):p=12*E*I*1.2/(G*A*L*L);return 12*E*I/L**3/(1+p),6*E*I/L**2/(1+p),(4+p)*E*I/L/(1+p)
    def hr(I):k1,k2,k3=b(I);return k1*r*r+2*k2*r+k3,k2*r+k3
    ka=E*A/L;k=2.5*(ka+b(It)[0]);V=malt*s**3*g*9.81;d=(F*s*s+V)/k
    rad=max(ka*d*abs(cos(a))/A+b(It)[1]*d*abs(sin(a))*t/2/It for a in np.linspace(0,pi,181))
    kt=2.5*hr(Ia)[0];th=V*arm*s/kt;mom=hr(Ia)[1]*th*ya/Ia;q=torque*s**3/(5*hr(It)[0]);tor=hr(It)[1]*q*t/2/It
    return k/1e6,(rad+mom+tor)/1e6
H=[(325.5,3.1,3.1),(333,4.1,4.1),(342,2.3,2.3)]
for x0 in(320,311):
  for n,h in(('solid',[]),('oil',H),('vent330',[(330,7,3.75)]),('vent322',[(322,7,3.75)])):
    P=props(x0,h);print(x0,n,round(P[0]*1e6),[tuple(round(v) for v in check(s,P)) for s in(1,sqrt(2))])
print([(x,round(inlet.solid(x),1)) for x in(311,318,322,325.5,329,333,337,342,345)])
