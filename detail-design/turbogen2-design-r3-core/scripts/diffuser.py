"""Radial diffuser exit state and the loss in the turn to the burner. TG200 hot ceiling."""
from math import *
R=287.05;cp=1005.
def run(ct2,cm2,T3,P2t,r2=.107933,b=.011,m=1.045,loss=.214,vane=None,K=.30):
    """march in radius. vane=(r_in/r2,r_out/r2,exit angle deg from radial). loss = fraction of exit KE, spread to r=1.6 r2"""
    n=400;out=[];q2=(ct2**2+cm2**2)/2;ct=ct2;Pt=P2t
    for i in range(n+1):
        x=1+.6*i/n;r=r2*x;h=loss*q2*(x-1)/.6;Pt=P2t*exp(-h/(R*T3))
        kang=ct2/x
        if vane and x>=vane[0]:
            f=min(1,(x-vane[0])/(vane[1]-vane[0]))
        else:f=0
        # continuity for Cr with given swirl or angle
        def dens(c):T=T3-c*c/2/cp;return Pt/(R*T3)*(T/T3)**2.5
        A=2*pi*r*b*.96;cr=m/(Pt/(R*T3)*A)
        for _ in range(60):
            if vane and x>vane[1]: ct_=ctv*vane[1]/x
            else: ct_=kang
            if f>0 and x<=vane[1]:
                a0=atan2(kang,cr);a=a0+(radians(vane[2])-a0)*f;ct_=cr*tan(a)
            cr=.5*cr+.5*m/(dens(hypot(cr,ct_))*A)
        if vane and x<=vane[1]:ctv=ct_
        T=T3-(cr**2+ct_**2)/2/cp;out.append((x,cr,ct_,degrees(atan2(ct_,cr)),hypot(cr,ct_)/sqrt(1.4*R*T),Pt,Pt*(T/T3)**3.5))
    x,cr,ct_,a,M,Pt,ps=out[-1];q=Pt-ps
    return dict(M3=M,swirl_deg=a,C=hypot(cr,ct_),Pt=Pt,ps=ps,q_over_P=q/Pt,turn_loss=K*q/Pt,Cp=(ps-out[0][6])/(out[0][5]-out[0][6]),M2=out[0][4],a2=out[0][3],path=out)
if __name__=='__main__':
    import sys;sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[2]/'turbogen2-solver'))
    from tgcycle import Machine,Ambient,solve
    m=Machine.load('TG200');r=solve(m,Ambient(20000,20));U=45000*pi/30*.107933
    T1=288.15-39.624+20;ct=cp*(r['T3_K']-T1)/U
    # impeller exit total pressure from the stage total: undo the diffuser loss
    for cm in(120,):
        P2t=r['P3_kPa']*1e3*exp(.214*(ct**2+cm**2)/2/(R*r['T3_K']))
        for name,v in(('vaneless',None),('low-solidity',(1.12,1.36,64)),('LS 60',(1.12,1.36,60)),('vaned',(1.12,1.5,50))):
            z=run(ct,cm,r['T3_K'],P2t,vane=v,m=r['air_kg_s']);print(name,{a:round(b,3) for a,b in z.items() if a!='path'})
