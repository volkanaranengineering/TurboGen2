"""Overspeed after load loss, blade containment thickness, bearing life, burst margin. First-pass estimates."""
from math import *
def overspeed(J,Pload=218e3,Pc=224.5e3,Pt=443e3,n0=45000,brake=None,cut=None,tau=.08,T=6.):
    """brake=(delay s, power W at rated speed); cut=(delay s) of fuel, then first-order decay of turbine power (stored gas, burner heat)"""
    w0=n0*pi/30;w=w0;t=0;dt=1e-4;pk=1;t120=None
    while t<T:
        n=w/w0;pt=Pt*(1-.6*(n-1));
        if cut is not None and t>cut:pt*=exp(-(t-cut)/tau)
        p=pt-Pc*n**2.6-1.3e3-(brake[1]*min(n,1) if brake and t>brake[0] else 0)
        w+=p/(J*w)*dt;t+=dt;pk=max(pk,w/w0)
        if t120 is None and w>1.2*w0:t120=t
        if w<.95*w0:break
    return pk,t120
def contain(m,r,rpm,L,tau,over=1.05):
    E=.5*m*(over*r*rpm*pi/30)**2;return E,sqrt(E/(L*tau))
if __name__=='__main__':
    for k in(200,400):
        s=sqrt(k/200);Jc,Jp=.0465*s**5,.0062*s**5;P=k/200;n=45000/s;print('TG',k)
        for nm,a in(('no action',dict(J=Jc+Jp)),('brake after 5 ms',dict(J=Jc+Jp,brake=(.005,240e3*P))),('brake failed, fuel cut at 100 ms',dict(J=Jc+Jp,cut=.1)),('brake failed, fuel cut at 200 ms',dict(J=Jc+Jp,cut=.2)),('coupling failed, fuel cut at 100 ms',dict(J=Jc,cut=.1)),('coupling failed, fuel cut at 200 ms',dict(J=Jc,cut=.2))):
            pk,t=overspeed(n0=n,Pload=218e3*P,Pc=224.5e3*P,Pt=443e3*P,**a);print('  %-40s peak %.1f%%  120%% at %s'%(nm,100*pk,t and round(t,2)))
        for nm,m,r,L,tau in(('R1',.0076+.006,.0835,52,700e6),('R2',.0107+.007,.0855,52,700e6),('R3',.0175+.008,.0855,54,700e6),('impeller blade outer third',.0045,.100,52,480e6)):
            E,t=contain(m*s**3,r*s,n,L*s/1e3,tau);print('  contain %-26s %.2f kJ, thickness %.1f mm'%(nm,E/1e3,t*1e3))
    for nm,C,F,rpm in(('TG200 mean',16.5e3,330,45000),('TG200 worst',16.5e3,560,45000),('TG400 mean',29e3,660,31820),('TG400 worst',29e3,1120,31820)):
        q=1 if '200' in nm else 2;P=.44*150*q+1.2*(F+300*q);print(nm,'P %.0f N, basic L10 %.0f h'%(P,(C/P)**3*1e6/60/rpm))
