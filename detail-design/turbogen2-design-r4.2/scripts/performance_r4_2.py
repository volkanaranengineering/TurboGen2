"""Cycle with the 1% inlet loss at the inlet (Revisions 3 to 4.1 booked it after the compressor). Turbine geometry unchanged. System loads included."""
import sys,json
from pathlib import Path
from math import *
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT/'turbogen2-design-r3-systems/scripts')]
import base
from base import _s,machine,point
import surge
S=dict(bleed=.0033,extra_kW=1.1,drag_W=1671.)
def use_inlet_loss(on=True,loss=.01):
    m=machine(200)
    a=base.src.replace('P2 = Pa = amb.P_psia','Pa = amb.P_psia\n    P2 = Pa*%r'%(1-loss));assert a!=base.src
    exec(compile(a if on else base.src,'cycle_inlet','exec'),_s.__dict__);base.solve=_s.solve
    m.design['burner_dP']=1-.96*(1-(.02 if on else .03))
def sm(r):return float(surge.sm(r)[0])
def env(eta=0):
    return [point(200,ft,c,eta=eta,**S) for ft in range(0,20001,2000) for c in range(-20,21,10)]
def summary():
    o={}
    for nm,eta in(('rated',0),('turbine_6_points_worse',-.06)):
        E=env(eta);h=max(E,key=lambda r:r['T4_K']);l=min(E,key=sm);t=base.design(200)[0]
        pw=[q['power_kW'] for q in t.rows if q['row'][0]=='R'];d=h['mixed_K']-h['T5_K'];T2=h['mixed_K']-d*pw[0]/sum(pw);T3=T2-d*pw[1]/sum(pw)
        o[nm]=dict(points_valid=sum(bool(r['valid']) for r in E),points=len(E),max_burner_exit_K=round(float(h['T4_K']),1),at=[h['ft'],h['delta_C']],
          lowest_surge_margin_pct=round(sm(l),1),surge_at=[l['ft'],l['delta_C']],rpm=[round(float(f(r['rpm'] for r in E))) for f in(min,max)],max_fuel_kg_h=round(float(max(r['fuel_kg_h'] for r in E)),1),max_line_A=round(float(max(r['line_A'] for r in E))),
          mean_gas_C={k:round(float(v)-273) for k,v in dict(nozzle_1=h['T4_K'],nozzle_2=T2,nozzle_3=T3,exit=h['T5_K']).items()},hot_streak_C=round(.2*float(h['T4_K']-h['T3_K'])))
    P=[(0,-20),(0,0),(0,20),(10000,20),(20000,20)]
    o['points_200_kW']=[dict(ft=a,delta_C=b,**{k:round(float(r[k]),n) for k,n in(('rpm',0),('air_kg_s',2),('PRc',2),('T3_K',0),('T4_K',0),('fuel_kg_h',1),('Pt_kW',1),('Pc_kW',1),('shaft_kW',1),('line_A',0))},surge_margin_pct=round(sm(r),1)) for a,b in P for r in[point(200,a,b,**S)]]
    r=point(200,0,0,eta=-.06,**S);o['fuel_sea_ISA_turbine_6_worse']=round(float(r['fuel_kg_h']),1)
    o['part_load_fuel_kg_h']={str(kW):[round(float(point(200,*q,load=kW/200,**S)['fuel_kg_h']),1) for q in((0,0),(20000,20))] for kW in(100,120,140,160,180,200)}
    return o
if __name__=='__main__':
    for on in(False,True):
        use_inlet_loss(on);print('loss at inlet' if on else 'Revision 4.1 booking',json.dumps(summary(),default=float))
