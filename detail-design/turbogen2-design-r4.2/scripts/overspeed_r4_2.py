"""Overspeed at all 55 operating points, all protection cases. Same rotor model as protect.py, but turbine and compressor power, speed and load are taken from each point."""
import sys,csv
from pathlib import Path
from math import *
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'turbogen2-design-r3-systems/scripts'))
from base import point,NoMatch
JC,JP,JT=.0465,.0062,.037;W0=45000*pi/30
def run(J,Pt,Pc,n0,drag=3e3,trip=None,cut=None,delay=.1,tau=.08,accel=None,T=1.2,exp_c=2.6,dt=1e-4):
    """trip: speed fraction; accel: (limit in %/s, confirm time s); cut: fixed time. Returns peak %, time of command s"""
    w=n0*W0;t=0;pk=n0;tc=cut;hold=0
    while t<T:
        n=w/W0;x=n/n0;p=Pt*(1-.6*(x-1))
        if tc is not None and t>tc+delay:p*=exp(-(t-tc-delay)/tau)
        a=(p-Pc*x**exp_c-drag)/(J*w)
        if tc is None:
            hold=hold+dt if accel and 100*a/W0>accel[0] else 0
            if (trip and n>=trip) or (accel and hold>=accel[1]):tc=t
        w+=a*dt;t+=dt;pk=max(pk,w/W0)
        if a<0 and tc is not None and t>tc+delay:break
    return 100*pk,tc
def cases(r,TRIP,ACC):
    Pt=float(r['Pt_kW'])*1e3;Pc=float(r['Pc_kW'])*1e3;n0=float(r['rpm'])/45000;L=float(r['shaft_kW'])*1e3
    tm=.03*W0*n0/((Pc+L)/((JC-JT+JP)*W0*n0)+Pt/(JT*W0*n0))/n0  # 3% of rated speed between the ends
    o={}
    o['load lost, trip']=run(JC+JP,Pt,Pc,n0,trip=TRIP)
    o['coupling lost, trip']=run(JC,Pt,Pc,n0,trip=TRIP)
    o['coupling lost, trip, slow valve']=run(JC,Pt,Pc,n0,trip=TRIP,delay=.2)
    o['shaft parted, 3% difference']=run(JT,Pt,0,n0,0,cut=tm)
    if ACC:o['shaft parted, acceleration']=run(JT,Pt,0,n0,0,accel=ACC)
    o['shaft parted, speed trip only']=run(JT,Pt,0,n0,0,trip=TRIP)
    if ACC:o['shaft parted, acceleration, slow valve']=run(JT,Pt,0,n0,0,accel=ACC,delay=.2)
    o['shaft parted, 3% difference, slow valve']=run(JT,Pt,0,n0,0,cut=tm,delay=.2)
    o['shaft parted, speed trip only, slow valve']=run(JT,Pt,0,n0,0,trip=TRIP,delay=.2)
    o['a_coupling']=(100*(Pt-Pc-3e3)/(JC*W0*n0)/W0,0);o['a_load']=(100*(Pt-Pc-3e3)/((JC+JP)*W0*n0)/W0,0);o['a_shaft']=(100*Pt/(JT*W0*n0)/W0,0)
    o['t3']=(tm*1e3,0)
    return o
def points():
    P=[]
    for ft in range(0,20001,2000):
        for c in range(-20,21,10):
            for eta in(0,-.06):P.append((ft,c,eta,point(200,ft,c,bleed=.0033,extra_kW=1.1,drag_W=1671.,eta=eta)))
    return P
def job(a):
    ft,c,eta,TRIP,ACC=a;r=point(200,ft,c,bleed=.0033,extra_kW=1.1,drag_W=1671.,eta=eta);return a,cases(r,TRIP,ACC)
SETS=dict(revision_4_1=(1.07,None),revision_4_2=(1.05,(47.,.010)))
def worst(etas=(0,-.06)):
    """worst value of every case over the 55 points, with the turbine as designed and 6 points worse"""
    import multiprocessing as mp
    J=[(ft,c,eta,*S) for S in SETS.values() for ft in range(0,20001,2000) for c in range(-20,21,10) for eta in etas]
    with mp.Pool() as p:R=p.map(job,J,8)
    o={}
    for nm,S in SETS.items():
        w=o[nm]={}
        for (ft,c,eta,*q),z in R:
            if tuple(q)!=S:continue
            for k,(v,t) in z.items():
                if k not in w or v>w[k]['value']:w[k]=dict(value=round(v,1),ft=ft,delta_C=c,turbine_efficiency_loss_points=-100*eta)
    return o
if __name__=='__main__':
    for n,w in worst().items():
        print(n)
        for k,v in w.items():print('  %-46s %s'%(k,list(v.values())))
