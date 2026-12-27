"""First estimate: deck, exciter and box temperatures above the compressor case with the blanket, running and after shutdown; brake dump into the converter coolant."""
import numpy as np
SB=5.67e-8
def sheet(Tcase,Tbay,blanket,htop=8.,hside=3.,k=130.,t=1.2e-3,R=190.4e-3,z=.198,W=.16,kb=.03,n=161):
    """1-D fin across the deck (y) over the case; radiation and conduction or weak convection across the air gap. Returns peak sheet and blanket surface temperature, C"""
    y=np.linspace(-W,W,n);dy=y[1]-y[0];rs=R+(blanket+.0012 if blanket else 0);gap=np.maximum(z-np.sqrt(np.maximum(rs**2-y**2,0)),1.5e-3);T=np.full(n,Tbay+20.);Ts=np.full(n,Tcase*1.)
    for _ in range(400):
        ka=.031;hg=np.maximum(ka/gap,2.)          # still air, or weak convection where the gap is wide
        hr=4*SB*(((T+Ts)/2+273)**3)/(1/.2+1/.15-1)     # foil blanket or steel 0.2, aluminium 0.15
        U=hg+hr
        if blanket:Ts=(kb/blanket*Tcase+U*T)/(kb/blanket+U)
        A=np.zeros((n,n));b=np.zeros(n);g=k*t/dy**2
        for i in range(n):
            A[i,i]=U[i]+htop
            for j in(i-1,i+1):
                if 0<=j<n:A[i,i]+=g;A[i,j]-=g
            b[i]=U[i]*Ts[i]+htop*Tbay
        Tn=np.linalg.solve(A,b)
        if abs(Tn-T).max()<.01:break
        T=.5*T+.5*Tn
    return T.max(),(Ts.max() if blanket else Tcase)
def box(Tcase,Tbay,blanket,gap,h_out,ratio,eps=.15,kb=.03):
    """uncooled box: one face to the case, `ratio` = other surface over facing surface"""
    T=Tbay+10.
    for _ in range(300):
        Ts=Tcase
        for _ in range(50):
            U=.031/gap+4*SB*(((T+Ts)/2+273)**3)/(1/.2+1/eps-1)
            Ts=(kb/blanket*Tcase+U*T)/(kb/blanket+U) if blanket else Tcase
        T=.5*T+.5*(U*Ts+h_out*ratio*Tbay)/(U+h_out*ratio)
    return T
def brake(kJ=200.,kW=240.,rise_uncooled=140.,tau=15.,flow=35.,Tin=72.4):
    """resistor lumped mass cooled with time constant tau into the coolant; worst coolant temperature reaching the converter"""
    C=kJ/rise_uncooled;mc=flow/60*1.05*3.4;Tr=Tin;t=0;dt=.01;pk=0;rm=0;dump=kJ/kW
    while t<120:
        q=C*(Tr-Tin)/tau;Tr+=dt*((kW if t<dump else 0)-q)/C;pk=max(pk,q/mc);rm=max(rm,Tr-Tin);t+=dt
    return pk,rm
def contactor(I=500.,mohm=.62,flow=4.,Tin=75.,Tbay=70.,cooled=True):
    """main contactors and fuse. 200 kW at 400 V is 500 A. Resistance: two contactors 0.2 each, fuse 0.12, joints and bars 0.1 milliohm (assumed)"""
    q=I*I*mohm/1e3
    if not cooled:return dict(loss_W=round(q),box_inside_C=round(Tbay+q/(8*.085)))   # 0.085 m2 outside, 8 W/m2K
    Tp=Tin+q/(flow/60*1.05*3400);return dict(loss_W=round(q),plate_C=round(Tp,1),bars_C=round(Tp+q*.11),box_inside_C=round(Tp+q*.03))   # pad and bars 0.11 K/W, air inside about 0.03 K/W above the plate (assumed)
def run():
    o={}
    o['contactor box']={f'{m} milliohm':dict(uncooled=contactor(mohm=m,cooled=False),with_cold_plate=contactor(mohm=m)) for m in(.4,.62,.8)}
    for nm,Tc,Tb,ht,ho in(('running, case 238 C, bay air 70 C',238,70,8,8),('after shutdown, case 200 C, still bay air 90 C',200,90,5,5)):
        o[nm]={k:dict(deck_sheet_peak_C=round(sheet(Tc,Tb,b,ht)[0]),exciter_C=round(box(Tc,Tb,b,(.016-b),ho,3.)),blanket_outside_C=round(sheet(Tc,Tb,b,ht)[1])) for k,b in(('bare case',0),('5 mm blanket',.005))}
    o['brake dump 200 kJ into the coolant ahead of the converter']={f'time constant {tau} s':dict(zip(('coolant_rise_K','resistor_rise_K'),[round(v) for v in brake(tau=tau)])) for tau in(5,10,20)}
    return o
if __name__=='__main__':
    import json;print(json.dumps(run(),indent=1))
