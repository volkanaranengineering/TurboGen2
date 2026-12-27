import csv,json,sys
from math import *
import alternator as al
D=__import__('pathlib').Path(__file__).with_name('baseline-mass.csv')
def mass(k):
    s=sqrt(k/200);g=s**3;rows=[r for r in csv.DictReader(open(D)) if r['kW']==str(k)];old={r['part']:float(r['kg']) for r in rows}
    drop=[p for p in old if p.startswith(('Wheel','Blade set','Stub'))or p in('Rotor yoke','Magnet segments','Retaining sleeve','Stator steel','Cu winding','Jacket and covers','Fittings')]
    base=sum(old.values());keep=base-sum(old[p] for p in drop);a=al.size(k,538)
    ro=lambda d,h,l,r:pi/4*(d*d-h*h)*l*r*1e-9*g
    jac=pi/4*((a['stator_od_mm']+14*s)**2-a['stator_od_mm']**2)*.62*263*s*2700e-9+2*pi/4*(a['stator_od_mm']+14*s)**2*9*s*2700e-9
    new={'Turbine drum with roots':(10.95+1.91)*g,'Turbine blades (MAR-M 247)':1.107*g,'Impeller with blades':3.80*g,'Tunnel shaft, front shaft and bolts':(ro(60,46,155,7850)+ro(98,46,6,7850)+ro(35,20,68,7850)+(.157+.41)*g),
     'Alternator rotor':a['rotor_kg'],'Stator iron':a['iron_kg'],'Copper':a['copper_kg'],'Jacket and covers':jac,'Turbine blade containment ring':pi*.2395*(.038*.006+.056*.007+.056*.0085)*8220*g,'Thicker impeller case':1.05*g,'Wider case, diffuser and deswirl vanes':.65*g,'Structural cone and sliding rear mount':1.3*g,'Bearing nuts, seals and liner pins':.5*g,'Fire bulkheads and high-voltage insulation':1.2*g,'Squirrel cages and dampers (allowance)':2*g}
    sub=keep+sum(new.values());return dict(kW=k,baseline=base,new=new,kept=keep,fittings=.07*sub,total=1.07*sub,removed={p:old[p] for p in drop})
if __name__=='__main__':
    for k in(200,400):
        r=mass(k);print(json.dumps({a:(b if not isinstance(b,dict) else {c:round(d,2) for c,d in b.items()}) for a,b in r.items()}))
