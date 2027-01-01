"""TG200 R4.2, sea level ISA: 300 s run. Gas path = project cycle model (inlet loss, bleed) solved quasi-steadily for a given speed and fuel flow; the power left over accelerates the rotor.
Inside the component maps (corrected speed 84 to 106%) everything comes from the project maps. Below that (start, idle) the maps are extended by similarity rules marked ASSUMED."""
import base4,json,sys
import numpy as np
from math import *
from base import *
from base import _s
from tgcycle import electrical,gas
from tgcycle.maps import interp2,interp1
m=machine(200);d,C,H=m.design,m.compressor,m.turbine
J=.0465+.0062;W0=45000*pi/30;KG=.45359237
amb=Ambient(0,0);T2=amb.T_R;Pa=amb.P_psia;P2=Pa*.99;TS,PS=518.67,14.695951
NS=45000*m.speed_fraction(amb);NI=33000.
cap0=lambda PR:sqrt(1-PR**-2)/sqrt(1-2.875**-2)
def comp(nc,R):
    k=min(max(R,1.),3.)
    f=lambda n,a:interp2(C['speed'],C['Rline'],C[n],a,k)
    a=max(nc,.84);Wc,PR,e=f('Wc_lbm_s',a),f('PR',a),f('eta',a);Wc*=1+.14*(R-k)
    if nc<.84:                                   # ASSUMED: work ~ speed^2, flow ~ speed^1.9 (surge side) to ^1.5 (choke side), efficiency falls slowly
        x=nc/.84;w=(PR**.2857-1)/e;e2=e*(1-.45*(1-x)**2);PR=(1+w*x*x*e2)**3.5;Wc*=x**(1.9-.2*(k-1));e=e2
    return Wc,PR,e
def turb(nt,PR):
    if PR>=2.875:return interp2(H['speed'],H['PR'],H['Wc_lbm_s'],nt,PR),interp2(H['speed'],H['PR'],H['eta'],nt,PR)
    PR=max(PR,1.0005)                            # ASSUMED: Stodola flow law, efficiency parabola in speed ratio
    v=nt/sqrt(1-PR**-.25)/(1.0/sqrt(1-4.**-.25));return interp2(H['speed'],H['PR'],H['Wc_lbm_s'],nt,2.875)*cap0(PR),.885*max(.05,1-.55*(v-.95)**2 if v>.95 else 1-1.0*(.95-v)**2)
def effb(n):return float(np.interp(n,[.1,.2,.4,.6],[.75,.85,.96,.99])) # ASSUMED below 60% speed
def path(rpm,fuel,bleed,x):
    """x: Rline, exhaust head"""
    nc=rpm/sqrt(T2/TS)/C['Nref_rpm'];Wc,PRc,ec=comp(nc,x[0]);W=Wc*(P2/PS)/sqrt(T2/TS);P3=P2*PRc
    h2=gas.t2h(T2);h3=h2+(gas.t2h(gas.sp2t(gas.pt2s(P2,T2),P3))-h2)/ec;A=W*(1-bleed)
    q=fuel*d['LHV_BTU_lbm']*effb(rpm/45000);Wb=A*(1-d['cooling_fraction']);T4=gas.h2t((Wb*h3+q)/(Wb+fuel),fuel/Wb);Wg=A+fuel;far=fuel/A;h4=(A*h3+q)/Wg;Tm=gas.h2t(h4,far)
    P4=P3*(1-d['burner_dP']);P5=Pa*(1+.04*x[1])/(1-d['duct_dP']*min(1,(nc/.92)**2));PRt=max(P4/P5,1.0005)
    nt=rpm/sqrt(T4/TS)/H['Nref_rpm'];cap,et=turb(nt,PRt)
    h5=h4-et*(h4-gas.t2h(gas.sp2t(gas.pt2s(P4,Tm,far),P5,far),far));T5=gas.h2t(h5,far);P6=Pa*(1+.04*x[1])
    Ts=gas.sp2t(gas.pt2s(max(P6,Pa),T5,far),Pa,far);rho=Pa*144/(interp1(d['gas_R_FAR'],d['gas_R'],far)*Ts*_s.JOULE);v=sqrt(max(0.,2*(h5-gas.t2h(Ts,far))*_s.GRAVITY*_s.JOULE))
    r=np.array([Wg*sqrt(T4/TS)/(P4/PS)/cap-1,(Wg-d['exhaust_area_in2']*rho*v/144)/max(Wg,.05)])
    return r,dict(T4=T4/1.8,T5=T5/1.8,T3=gas.h2t(h3)/1.8,PR=PRc,P3=P3*6.894757/100,air=W*KG,Pt=Wg*(h4-h5)*_s.BTU_S_TO_W,Pc=W*(h3-h2)*_s.BTU_S_TO_W,R=x[0],nc=nc)
X=np.array([2.2,.4])
def match(rpm,fuel,bleed):
    global X
    f=fuel/3600/KG;r,s=path(rpm,f,bleed,X)
    for i in range(30):
        if abs(r).max()<1e-6:break
        K=np.column_stack([(path(rpm,f,bleed,X+h)[0]-r)/1e-5 for h in 1e-5*np.eye(2)]);st=np.linalg.solve(K,r);l=1.
        while l>1e-3:
            y=X-l*st
            if y[1]>1e-7 and y[0]>-4:
                r2,s2=path(rpm,f,bleed,y)
                if abs(r2).max()<abs(r).max():X,r,s=y,r2,s2;break
            l/=2
        else:break
    s['res']=abs(r).max();return s
def shaft(rpm,dc):
    return electrical.trim(m.electrical,rpm,dc)['shaft_W'] if dc>0 else 0.
def drag(rpm):n=rpm/45000;return d['drag_N2_W']*n**2+d['drag_N3_W']*n**3+1671*n**2
LOAD=[(0,0),(72,0),(77,50),(92,50),(96,120),(131,120),(132,200),(170,200),(170.5,90),(184,90),(185,180),(193,180),(193.7,60),(201,60),(202,160),(210,160),(210.7,110),(217,110),(220,140),(252,140),(262,0),(301,0)]
T_CR=6.
T_ACC,T_DEC=56.,268.
def speed_ref(t):
    if t<T_ACC:return NI
    if t<T_DEC:return min(NS,NI+(t-T_ACC)*1500)
    return max(NI,NS-(t-T_DEC)*1400)
def run(T=300.,dt=.02,out=None):
    rpm=0.;t=0;ff=0.;lit=None;I=0.;rows=[];cmd=0;bl=1.;rel=False;pf=0.
    while t<=T+1e-9:
        n=rpm/45000;load=float(np.interp(t,*zip(*LOAD)))*1e3
        st=0.
        if not rel:
            w=rpm*pi/30;st=min(12.,15e3/max(w,1))*w*min(1,max(0,t-T_CR)/.4)*(1-min(1,max(0,(n-.50)/.05)))
            if n>=.55:rel=True
        if lit is None and n>=.12:lit=t           # valves open, igniters on since start
        b=.08*bl
        burn=lit is not None and t>lit+1.0
        # below about 27% speed the flow match is not usable: project start model (compressor power ~ n^2.8, assumed turbine share), ASSUMED air flow 0.97 kg/s x speed
        wl=min(1,max(0,(n-.24)/.05)) if burn else 0;s=None
        if wl>0:s=match(rpm,ff,b+.0033)
        if wl<1:
            k=348e3*n**2.8/.93**2.8;fl=0 if not burn else 1-exp(-(t-lit-1.)/.5);air=.97*n+1e-4
            share=0 if not burn else float(np.interp(n,[.10,.20,.30],[.25,.55,.80]))*min(1,(t-lit-1.)/2)
            T3=288.15+190*(n/.953)**2;h=ff/3600*42.8e6*effb(n)*fl/(1120*air) if burn else 0
            u=dict(T4=T3+h,T5=288.15+60*(n/.953)**2+.96*h,PR=1+2.8*n*n,P3=(1+2.8*n*n)*1.003,air=air,Pt=k*share,Pc=k,R=0,nc=n,res=0)
            s=u if s is None else {c:wl*s[c]+(1-wl)*u[c] for c in u}
        g=1.1e3 if n>.6 else 0
        brake=240e3*min(1,max(0,(rpm-NS*1.005)/(NS*.01))) if t>T_ACC else 0
        el=shaft(rpm,load+g) if n>.6 else 0
        P=s['Pt']-s['Pc']-drag(rpm)+st-el-brake
        acc=P/(J*max(rpm,150)*pi/30)*30/pi         # rpm/s
        rows.append((t,rpm,ff if lit is not None else 0,s['T4'],s['T5'],s['P3'],s['air'],(load-(st/.9 if st>0 else 0))/1e3,st/1e3,acc,s['R'],s['nc'],bl,brake/1e3,s['res']))
        # controller
        if lit is None:cmd=0
        elif rpm<NI*.985 and t<T_ACC:             # start: acceleration loop, exhaust and turbine temperature limit
            tgt=45000*float(np.interp(n,[.12,.2,.45,.65,.73],[.030,.036,.040,.036,.012]))
            I+=(tgt-acc)*2.2e-3*dt*(1+6*n);I=min(max(I,-2),60);cmd=12+I if t>lit+2.5 else 12
            cmd=min(cmd,12+max(0,t-lit-2)*1.5,ff+.05*(1150-s['T4']) if s['T4']>1100 else 99)
            cmd=max(cmd,10)
        else:
            e=(speed_ref(t)-rpm)/45000
            if t<T_ACC and not globals().get('_h'):globals()['_h']=1;I=ff-500*e
            fe=.50*(load/2e3)*NS/45000+0         # load feed-forward, kg/h
            k=500.;u=I+k*e+fe;hi=1.15*s['P3']*float(np.interp(n,[.6,.73,.95],[19.5,19.,22.7]));lo=20. if n<.85 else 26.
            cmd=min(max(u,lo),hi)
            if cmd==u or (cmd==lo and e>0) or (cmd==hi and e<0):I+=420*e*dt
        ff+=(cmd-ff)*min(1,dt/.12) if lit is not None else 0
        want=1. if (n<.70 or (t>T_DEC and t<T_DEC+9)) else 0.;bl+=np.clip(want-bl,-dt/.8,dt/.3)
        rpm=max(5. if t>=T_CR else 0.,rpm+acc*dt);t+=dt
    return np.array(rows)
COL='t rpm fuel T4 T5 P3 air kW starter acc R nc bleed brake res'.split()
if __name__=='__main__':
    for kW in(0,50,100,200):   # check against performance_r4_2 numbers
        f={0:None,50:None,100:75.9,200:102.7}[kW]
        if f:s=match(NS,f,.0033);print(kW,f,round(s['T4'],1),round(s['T5'],1),'surplus W',round(s['Pt']-s['Pc']-drag(NS)-shaft(NS,kW*1e3+1100)))
    T=float(sys.argv[1]) if len(sys.argv)>1 else 300;a=run(T);np.save('run.npy',a)
    for t in [0,.5,1,2,3,4,5,6,8,10,12,14,16,18,20,22,24,26,28,30,35,40,50,55,57,59,61,63,65,70,75,80,91,95,100,125,130.5,131,131.5,132,133,140,165,170.4,171,172,175,184.5,185,186,192,194,195,200,202,203,209,211,215,225,250,256,262,266,269,272,275,280,290,299]:
        if t<=T:r=a[int(round(t/.02))];print(' '.join(f'{c}={v:.3g}' if c in('R','nc','res','bleed') else f'{c}={v:.1f}' for c,v in zip(COL,r)))
