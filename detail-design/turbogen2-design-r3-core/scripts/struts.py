"""Hand check of the five front bearing (inlet) struts with the mount arms on the inlet shell: stiffness, stress, critical speeds.
Engine bending no longer passes through the struts. They carry the bearing load and the alternator hung on the structural cone.
Aluminium beams, full span from the hub ring (radius 57) to the barrel bore (159.8), fixed at both ends. Help from the inlet plates is left out.
Corrects the first version, which used a 45 mm span and 68 mm mean radius by mistake."""
import numpy as np
from math import *
E,G=71e9,27e9
N_,RH,RO=5,57e-3,159.8e-3   # count, radii m (TG200)
# real tapered section, x 311 to 355, 18 mm thick, with the three oil drillings (from strut_section.py of the systems design)
A0,IT0,IA0,YA0,T0=0.0004265,9.706e-09,5.286e-08,0.02893,0.018   # area, thin-way and long-way inertia, edge distance, thickness; m
def check(s,F=10e3,g=6.,malt=26.,arm=.217,torque=420.):
    """F bearing load N (TG200), malt alternator kg, arm m from bearing to alternator, torque N m (about 10 x rated, short circuit)"""
    L,r=(RO-RH)*s,RH*s;A,It,Ia,ya,t=A0*s*s,IT0*s**4,IA0*s**4,YA0*s,T0*s
    def b(I):
        p=12*E*I*1.2/(G*A*L*L);return 12*E*I/L**3/(1+p),6*E*I/L**2/(1+p),(4+p)*E*I/L/(1+p)
    def hubrot(I):k1,k2,k3=b(I);return k1*r*r+2*k2*r+k3,k2*r+k3          # stiffness of one strut against hub rotation; end moment at the hub per radian
    ka=E*A/L;k=N_/2*(ka+b(It)[0]);V=malt*s**3*g*9.81;F=F*s*s+V;d=F/k
    rad=max(ka*d*abs(cos(a))/A+b(It)[1]*d*abs(sin(a))*t/2/It for a in np.linspace(0,pi,181))
    ktilt=N_/2*hubrot(Ia)[0];th=V*arm*s/ktilt;mom=hubrot(Ia)[1]*th*ya/Ia
    q=torque*s**3/(N_*hubrot(It)[0]);tor=hubrot(It)[1]*q*t/2/It
    return k,ktilt,rad/1e6,mom/1e6,tor/1e6
if __name__=='__main__':
    from dynamics import core,critical
    for k in(200,400):
        s=sqrt(k/200);K,Kt,a,b,c=check(s);cage=4e7
        print('TG%d struts %.0f MN/m, tilt %.2f MN m/rad, MPa: radial %.0f, alternator %.0f, torque %.0f, sum %.0f'%(k,K/1e6,Kt/1e6,a,b,c,a+b+c))
        e=1/(1/cage+s/K);print('   cage and struts %.1f MN/m'%(e*s/1e6),(critical(core(s),e,s)[0]/(45000/s)).round(3))
