"""Rematch the cycle with the version 1 turbine and alternator."""
import sys,json,copy
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[2]/'turbogen2-solver'))
from math import *
from turbine import Turbine,report
from tgcycle import Machine,Ambient,solve,NoMatch
SPLIT=[.013,.006,.003,.003,0,0]
SHAPE=dict(Dm=[.170942,.1755,.18],psi=[1.2,.95,.78],rx=[.36,.52,.56],cx=[238,245,253,263,250,262])
EXTRA=.03     # inlet 1%, diffuser vanes and turn to burner 2% (diffuser.py), taken as total pressure loss after the compressor
BD=1-(1-.04)*(1-EXTRA)
CAP=1.04      # turbine flow capacity above the compressor's hot-ceiling point; moves every match away from surge. Blade angles open, annulus area is unchanged
SEA=.92       # rated sea-level speed fraction (was 0.90), for surge margin
KE=1.08      # back-EMF ratio to the archived machine
def machine(k,t,duct,ke=KE,**kw):
    d=json.load(open(__import__('pathlib').Path(__file__).resolve().parents[2]/f'turbogen2-solver/tgcycle/data/TG{k}.json'))
    H=dict(Nref_rpm=t.nc,speed=[.85+.025*i for i in range(17)],PR=[2.875+.125*j for j in range(26)],Wc_lbm_s=[],eta=[])
    for n in H['speed']:
        q=[t.operating(p,n) for p in H['PR']]
        H['Wc_lbm_s'].append([x['Wc']/.45359237 for x in q]);H['eta'].append([x['eta'] for x in q])
    d['turbine']=H;d['design'].update(cooling_fraction=sum(SPLIT),duct_dP=duct,burner_dP=BD,sea_speed_fraction=SEA,max_tip_speed_m_s=max(r['tip_mm'] for r in t.rows)*pi*t.rpm/60000)
    d['electrical']['Ke_LLpeak_V_rpm']*=ke
    return Machine(d,**kw)
def design(k,shape=SHAPE,split=SPLIT,ke=KE,verbose=False):
    s=sqrt(k/200);g=k/200
    # turbine sized for the compressor's own hot-ceiling point (Rline 2.02, P3 264.17 kPa, 1.0424 kg/s), whatever the added losses
    r0=dict(air=1.04237*g,P3=264.17e3);w=r0['air']+.0201*g;pw=443876*g;tc=481.54
    sh=dict(shape,Dm=[D*s for D in shape['Dm']],cx=[c*CAP for c in shape['cx']]);duct=.0175
    for it in range(3):
        P4=r0['P3']*(1-BD);PR=5.27354*(1-BD)/.96*(1-duct)/.99
        t=Turbine(rpm=45000/s,s=s,split=split,w=w*CAP,air=r0['air']*CAP,tc=tc,power=pw*CAP,PR=PR,P4=P4,**sh)
        P5=t.rows[-1]['Pout_kPa'];q=(P5-t.rows[-1]['static_kPa'])/P5;duct=.114*q
        if it<2:w=r0['air']+.0201*g*(t.T/1190)**2
    m=machine(k,t,duct,ke);r=solve(m,Ambient(20000,20))
    if verbose:print(round(r['fuel_kg_h'],3),round(r['T4_K'],1),round(r['mixed_K'],1),round(t.T,1),'Rline',r['Rline'],'PRt',r['PRt'],PR,'duct',duct)
    return t,m
def envelope(m,lf=1):
    out=[]
    for ft in range(0,20001,1000):
        for c in range(-20,21,10):
            try:out.append(solve(m,Ambient(ft,c),lf))
            except (NoMatch,ValueError) as e:print('FAIL',e)
    return out
if __name__=='__main__':
    t,m=design(200,verbose=True);report(t)
    for d in(0,-.03,-.06):
        m.d_eta_turbine=d;e=envelope(m);a=solve(m,Ambient(0,0));b=solve(m,Ambient(20000,20))
        print(d,sum(r['valid'] for r in e),'sea %.2f hot %.2f maxT4 %.0f maxmix %.0f maxI %.0f'%(a['fuel_kg_h'],b['fuel_kg_h'],max(r['T4_K'] for r in e),max(r['mixed_K'] for r in e),max(r['line_A'] for r in e)),'Tnc',min(r['T_Nc'] for r in e),max(r['T_Nc'] for r in e),'Rline',min(r['Rline'] for r in e))
