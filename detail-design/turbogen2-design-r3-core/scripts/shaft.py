"""Core shaft failure between impeller and turbine: free-turbine overspeed with an aft speed pickup, and shaft, bolt and flange stress. TG200; TG400 stresses are equal by scaling where loads scale."""
from math import *
def free(J,P=446e3,cut=.1,tau=.08,n0=45000,hold=True):
    """turbine alone. Power held until the fuel is cut, then decays. Power falls with speed as in safety.py"""
    w0=n0*pi/30;w=w0;t=0;dt=5e-5;pk=1
    while t<2:
        n=w/w0;p=P*max(0,1-.6*(n-1))*(1 if t<cut else exp(-(t-cut)/tau));w+=p/(J*w)*dt;t+=dt;pk=max(pk,w/w0)
    return pk
def goodman(mean,alt,uts,se):return 1/(mean/uts+alt/se)
if __name__=='__main__':
    for k in(200,400):
        s=sqrt(k/200);J=.037*s**5
        for c in(.03,.05,.1,.2,.45):print(k,'fuel cut effective at %.0f ms: peak %.1f%%; with 40 ms gas decay %.1f%%'%(c*1e3,100*free(J,446e3*s*s,c,.08,45000/s),100*free(J,446e3*s*s,c,.04,45000/s)))
    w=45000*pi/30;T=446e3/w;Jp=pi/32*(.060**4-.046**4);I=Jp/2
    tau=T*.03/Jp/1e6;W=20*9.81*6;M=W*.16;sb=M*.03/I/1e6;hoop=7850*w*w*((3.3)*.03**2+(.7)*.023**2)/4/1e6
    print('tunnel: torque %.0f Nm, shear %.1f MPa, 6 g bending %.1f MPa, spin hoop %.0f (120%%: %.0f) MPa'%(T,tau,sb,hoop,1.44*hoop))
    print('8x torque (surge or short circuit reaction) von Mises %.0f MPa'%hypot(hoop,sqrt(3)*8*tau))
    A=157e-6;F=117e3;ext=2200+4*M/.05;C=.2
    print('M16: preload %.0f MPa, service load %.0f N, alternating bolt stress %.1f MPa, preload/load %.0f'%(F/A/1e6,ext,C*ext/A/1e6/2,F/ext))
    A=14.2e-6;F=8500;ext=(3300+4*M/.082)/12;print('M5: preload %.0f MPa, service load each %.0f N, alternating %.1f MPa, preload/load %.0f; two bolts lost: friction ratio %.2f to 2x torque'%(F/A/1e6,ext,C*ext/A/1e6/2,F/ext,10*F*.12*.041/2/T))
