"""Blade stress and rupture margin for solid DS MAR-M 247 blades."""
from math import *
from cycle import *
RHO=8540.;N=31;CH=.022
def lmp_strength(T,h):
    # log-linear fit through the DS MAR-M 247 tests in NASA CR (TFE731 blade): 1033 K/724 MPa/100 h, 1255 K/207 MPa/90 h
    P=lambda T,h:T*(20+log10(h))/1000
    p1,p2=P(1033,100),P(1255,90);k=log(724/207)/(p2-p1)
    return 724*exp(-k*(P(T,h)-p1)),P(T,h)
TAPER=(.2,.35,.22);FILL=(.115,.116,.120)      # tip/root area, solidity fill; R3 stiffened for the 3rd engine order
def blade(q,w,s,taper,fill=.115):
    rh,rt=q['hub_mm']/2e3,q['tip_mm']/2e3;L=rt-rh
    m=pi*(rt**2-rh**2)*CH*s*fill*RHO/N
    A=m/(RHO*L*(1+taper)/2);n=400
    r=[rh+L*(i+.5)/n for i in range(n)];a=[A*(1-(1-taper)*(x-rh)/L) for x in r];dr=L/n
    F=0;sig=[]
    for x,y in zip(r[::-1],a[::-1]):
        F+=RHO*y*x*w*w*dr;sig.append((x,F/y))
    sig=sig[::-1];rcg=sum(x*y for x,y in zip(r,a))/sum(a)
    mid=min(sig,key=lambda z:abs(z[0]-(rh+.4*L)))[1]
    return dict(m=m,Aroot=A*1e6,Atip=A*taper*1e6,rcg=rcg,sroot=sig[0][1]/1e6,smid=mid/1e6,pull=m*rcg*w*w,J=N*sum(RHO*y*x*x*dr for x,y in zip(r,a)))
if __name__=='__main__':
    for k in(200,400):
        t,m=design(k);s=sqrt(k/200);w=45000/s*pi/30
        e0=solve(m,Ambient(20000,20));m.d_eta_turbine=-.03;e=solve(m,Ambient(20000,20));m.d_eta_turbine=0
        for q,tp,fl in zip(t.rows[1::2],TAPER,FILL):
            z=blade(q,w,s,tp,fl);T=q['Trel_K']*e0['mixed_K']/t.T/1.0
            Tn=q['Trel_K'];Tp=Tn*e['mixed_K']/e0['mixed_K'];Th=Tp+50
            al,P=lmp_strength(Th,3000)
            print(k,q['row'],{a:round(b,5 if a in('J','m','rcg') else 1) for a,b in z.items()},'Trel nom %.0f pess %.0f +50 %.0f'%(Tn,Tp,Th),'3000h allow %.0f margin mid %.2f'%(al,al/z['smid']),'root@%.0f: %.0f -> %.2f'%(Tp-60,lmp_strength(Tp-60,3000)[0],lmp_strength(Tp-60,3000)[0]/z['sroot']),'nominal+50 margin %.2f'%(lmp_strength(Tn+50,3000)[0]/z['smid']),'LMP %.1f'%P, '120%% root %.0f'%(1.44*z['sroot']))
