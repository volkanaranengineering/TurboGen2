"""Core rotor axial force across the envelope. Positive = aft. Gauge pressures against ambient bearing cavities."""
from cycle import *
def area(a,b):return pi*(a*a-b*b)*1e-6
GAS=287.05
def turbine_ref(t,rec,s,rd):
    """force at reference P4 from absolute pressures, and net projected area for the ambient term"""
    F=0;A=0;rs=33*s;ra=21*s
    for j in range(3):
        v,r=rec[2*j],rec[2*j+1];pi_,po=v['static_kPa']*1e3,r['static_kPa']*1e3
        inn=rd if j==0 else rs;out=ra if j==2 else rs
        ai=area(v['tip_mm']/2,inn);ao=area(r['tip_mm']/2,out)
        # casing wedge between inlet and exit tip radius: mean static acts aft-facing on the gas, forward
        aw=area(r['tip_mm']/2,v['tip_mm']/2);pm=(pi_+po)/2
        F+=pi_*ai-po*ao+pm*aw+r['flow']*v['Cax']-r['flow']*r['Cax'];A+=ai-ao+aw
    return F,A
def impeller(r,s,rb,k=.45):
    p0t=r['_P1'];T1=r['_T1'];w=r['rpm']*pi/30;R2=.107933*s;U=R2*w;m=r['air_kg_s']
    rho=p0t/(GAS*T1);Ae=area(67*s,22*s);C=m/(rho*Ae)
    for _ in range(9):
        Ts=T1-C*C/2010;ps=p0t*(Ts/T1)**3.5;C=m*GAS*Ts/(ps*Ae)
    Ct=1005*(r['T3_K']-T1)/U;Cr=.25*U;T2=r['T3_K'];Ts2=T2-(Ct**2+Cr**2)/2010
    P2t=p0t*(1+.90*(T2-T1)/T1)**3.5;p2=P2t*(Ts2/T2)**3.5
    n=400;rr=[(67*s+(R2*1e3-67*s)*(i+.5)/n) for i in range(n)];d=(R2*1e3-67*s)/n
    sh=lambda x:ps+(p2-ps)*((x*x-(67*s)**2)/((R2*1e3)**2-(67*s)**2))
    pa=r['_Pa']
    F=(ps-pa)*Ae+m*C+sum((sh(x)-pa)*2*pi*x*d*1e-6 for x in rr)
    q=[rb+(R2*1e3-rb)*(i+.5)/n for i in range(n)];e=(R2*1e3-rb)/n
    F-=sum((p2-.5*p2/(GAS*Ts2)*(k*w)**2*(R2**2-(x*1e-3)**2)-pa)*2*pi*x*e*1e-6 for x in q)
    return F,p2,ps
def isa(ft,dC):
    h=ft*.3048;T=288.15-.0065*h;P=101325*(T/288.15)**5.25588;return P,T+dC
def thrust(m,t,r,s,rb,rd,k=.45):
    P,T=isa(r['ft'],r['delta_C']);r=dict(r,_P1=P,_T1=T,_Pa=P)
    if '_rec' not in r:
        q=t.operating(r['PRt'],r['T_Nc'],rec=True);rec=t.last
    P4=r['P3_kPa']*1e3*(1-BD);F,A=turbine_ref(t,rec,s,rd);Ft=F*P4/t.P4-A*P
    Fi,p2,ps=impeller(r,s,rb,k);return Fi+Ft,Fi,Ft,p2/r['P3_kPa']/1e3
if __name__=='__main__':
    for kk in(200,400):
        t,m=design(kk);s=sqrt(kk/200);pts=[]
        for ft in range(0,20001,5000):
            for c in(-20,0,20):
                for lf in(1,.75,.5):
                    for de in(0,-.03):
                        m.d_eta_turbine=de
                        try:pts.append(solve(m,Ambient(ft,c),lf))
                        except NoMatch:pass
        for k in(.35,.45,.55):
            z=[thrust(m,t,p,s,60*s,55.5*s,k)[0] for p in pts];print(kk,len(pts),'swirl',k,'min %.0f mean %.0f max %.0f N'%(min(z),sum(z)/len(z),max(z)))
