from model import *
from math import log
gaps=[];audit=[];groups=['Cold','Burner','Hot','Drive','Exhaust','PMA','Systems']
def select(rows,k,**kw):return [r for r in rows if r['kW']==k and all(r[q]==v for q,v in kw.items())]
def one(*a,**kw):
 r,=select(*a,**kw)
 return r
for a in out:
 k=a['kW'];s=sqrt(k/200)
 b=select(bom,k);power=json.loads(Path(f'../final/TG{k}/design.json').read_text())['generator']['shaft_W']/1000
 sums={g:sum(r['kg'] for r in b if r['group']==g) for g in groups}
 assert abs(sum(sums.values())-a['dry_kg'])<1e-7
 analog=1.07*(a['core_kg']+sum(r['kg'] for r in b if r['part'] in ['Lube and pumps','ECU and harness']))
 def ref(m):return m*(power/180)**(log(274*.45359237/m)/log(650*.745699872/180))
 pmJ=sum(r['kg']*(r['outer_mm']**2+r['inner_mm']**2)/8e6 for r in b if r['part'] in ['Rotor yoke','Magnet segments','Retaining sleeve','PMA shaft'])
 disc=one(bom,k,part='Wheel C')['outer_mm']
 audit.append(dict(kW=k,**sums,analog=analog,shaft_kW=power,ref=ref(56.7),alt=ref(61.3),swap=a['dry_kg']-analog+ref(56.7),balance_mm=sqrt((38*s)**2+.85*(disc**2-(44*s)**2)),bolt_MPa=1.5*a['flange_N']/16/(36.6 if k==200 else 84.3),dog_MPa=a['design_torque']/(.027*4*36*s**3),PMA_J=pmJ,kJ=.0005*(a['Jcore']+pmJ)*(a['rpm']*pi/30)**2))
 for name in ['C','R1','R2','R3']:
  c=name=='C';al=9e-6 if c else 14e-6
  R=one(bom,k,part='Wheel '+name)['outer_mm']/2
  L=0 if c else one(blade,k,row=name)['span_mm']
  def closure(case):
   stress=0 if c else one(blade,k,row=name)['root_MPa']
   return one(checks,k,row=name,case=case)['rim_mm']+al*(-20*R if c else 200*L)+L*stress*(1 if case=='warm' else 1.21)/170000
  hot=closure('warm');gap=(.30 if c else .35)*s+hot
  adv=gap-closure('speed110')-al*(R+L)*50-.08*s
  gaps.append(dict(kW=k,row=name,closure=hot,cold=gap,run=gap-hot,adverse=adv,insert_ID=2*(R+L+gap)))
  assert adv>0
 for r in select(modes,k,mesh=48):
  base=one(modes,k,mesh=24,system=r['system'],stiffness=r['stiffness'])
  assert max(abs(r[q]/base[q]-1) for q in ['rpm1','rpm2','rpm3'])<.002
assert max(abs(r['relative_pct']) for r in meshes if r['elements']==160)<.01
save('clearance',gaps);save('audit',audit)
if __name__=='__main__':
 for r in audit+gaps:print(r)
materials=[]
for a in out:
 k=a['kW']
 for alloy in sorted(set(r['material'] for r in bom)):
  m=sum(r['kg'] for r in select(bom,k,material=alloy))
  materials.append(dict(kW=k,material=alloy,kg=m,percent=100*m/a['dry_kg']))
 assert abs(sum(r['kg'] for r in select(materials,k))-a['dry_kg'])<1e-6
save('materials',materials)
