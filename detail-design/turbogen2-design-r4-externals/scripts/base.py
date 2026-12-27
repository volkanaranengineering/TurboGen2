"""Shared data: cycle model of Design Revision 3 core, fluids, air bleed added to the cycle solver."""
import sys,inspect
from pathlib import Path
from math import *
import numpy as np
for p in(Path(__file__).resolve().parents[2]/'turbogen2-design-r3-core/scripts',):sys.path.insert(0,str(p))
import cycle
from cycle import design,Ambient,NoMatch
from tgcycle import solver as _s
# bleed leaves after the compressor and does no work in the turbine
src=inspect.getsource(_s._cycle).replace('h3 = h2 +','h3 = h2 +',1)
src=src.replace('Wb = W * (1 - d["cooling_fraction"])','W0, W = W, W * (1 - d.get("bleed", 0.0))\n    Wb = W * (1 - d["cooling_fraction"])')
src=src.replace('Pc = W * (h3 - h2)','Pc = W0 * (h3 - h2)').replace('air_kg_s=W * LBM_TO_KG','air_kg_s=W0 * LBM_TO_KG')
assert src.count('W0')==3
exec(compile(src,'cycle_with_bleed','exec'),_s.__dict__)
solve=_s.solve
_cache={}
def machine(k):
    if k not in _cache:_cache[k]=design(k)[1]
    return _cache[k]
def point(k,ft,dC,load=1.,bleed=0.,extra_kW=0.,drag_W=0.,eta=0.):
    """one operating point; extra_kW is added to the DC load, drag_W to the rated-speed shaft drag"""
    m=machine(k);d=m.design;m.d_eta_turbine=eta;d['bleed']=bleed;old=d['drag_N2_W'];d['drag_N2_W']=old+drag_W
    try:return solve(m,Ambient(ft,dC),load+extra_kW/k)
    finally:d['drag_N2_W']=old;d['bleed']=0.;m.d_eta_turbine=0.
def ambient(ft,dC):
    h=ft*.3048;T=288.15-.0065*h;P=101325*(T/288.15)**5.25588;return P,T+dC
# MIL-PRF-7808 grade 3 (ROYCO 808 sheet): 3.1 cSt at 100 C, 12.05 at 40 C, 7675 at -51 C; quadratic in log T through the three points
_x=np.log10([373.15,313.15,222.15]);_y=np.log10(np.log10(np.array([3.1,12.05,7675])+.7));_c=np.polyfit(_x,_y,2)
def oil_cSt(C):return 10**(10**np.polyval(_c,log10(C+273.15)))-.7
def oil_rho(C):return 952-.72*(C-15)
OIL_CP=2000.   # J/kg K near 100 C (tetraester 2140 at 99 C in NASA TP-1808 test oil; 2000 used)
def fuel_rho(C):return 804-.75*(C-15)
FUEL_CP=2000.
if __name__=='__main__':
    print({c:round(float(oil_cSt(c)),1) for c in(-51,-40,-30,-20,-5,40,80,90,100,120,150)})
    for b in(0,.003,.01,.02,.05,.08):
        for q in((0,0),(20000,20)):
            r=point(200,*q,bleed=b);print(b,q,round(float(r['fuel_kg_h']),2),round(float(r['T4_K'])),round(float(r['Rline']),3),r['valid'])
