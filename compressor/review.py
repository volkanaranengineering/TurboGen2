"""Replay compressor velocity triangles, diffuser exit and cooled turbine metal estimates."""
from build import *
import sys
base=Path.cwd()
sys.path.insert(0,str(base.parent/'aero'))
import thermal as th
os.chdir(base)
total=[]
for k in (200,400):
 p=Path(f'TG{k}');cold=th.nums(p/'envelope.csv');old=th.nums(Path('../aero')/p/'envelope.csv')
 turbine=th.Turbine(k);wall=[];stations=[]
 assert len(cold)==len(old)==105
 for x,y in zip(cold,old):
  assert x['valid']==y['valid']==1 and (x['ft'],x['delta_C'])==(y['ft'],y['delta_C'])
  x['pa']=th.pressure(x['ft'])
  wall+=th.evaluate(turbine,x,'matched')
  s=x['C_Nc'];r=x['Rline'];v=solve(k,s,r)
  theta=(x['rpm']/s/v['Nref'])**2
  root=sqrt(theta);U=root*v['U'];cx=root*v['C1'];ct=root*v['Cu2'];cm=root*v['Cm2']
  # Constant width vaneless diffuser. Angular momentum conserved to 1.60 D.
  d=v['D_mm']*.001;b=v['b_mm']*.001
  cu=ct/1.6;cr=cm/1.6;tt=theta*v['Tt2']
  for _ in range(40):
   ts=tt-(cu**2+cr**2)/(2*cp);ps=x['pa']*v['PR']*(ts/tt)**3.5
   cr=x['air_kg_s']*R*ts/(ps*pi*1.6*d*b*.96)
  assert abs(cr*ps*pi*1.6*d*b*.96/(R*ts)-x['air_kg_s'])<1e-7
  wc=x['air_kg_s']*root*P/x['pa']
  low=solve(k,s,1)
  stations.append(dict(ft=x['ft'],delta=x['delta_C'],Wc=wc,U=U,C1=cx,hub_beta=degrees(atan2(U*v['hub_mm']/v['D_mm'],cx)),tip_beta=v['beta1'],Mrel=v['Mrel'],Cm2=cm,Cu2=ct,beta2=degrees(atan2(U-ct,cm)),M2=v['M2'],alpha2=v['alpha2'],P2static=v['Ps2']*x['pa']/P/1000,Cr3=cr,Cu3=cu,M3=hypot(cr,cu)/sqrt(1.4*R*ts),P3static=ps/1000,low_edge_pct=100*(wc/low['Wc']-1),high_edge_pct=100*(solve(k,s,3)['Wc']/wc-1),flow_error_pct=100*(wc/v['Wc']-1),PR_error_pct=100*(x['PRc']/v['PR']-1),eta_error_pp=(x['etaC']-v['eta'])*100))
  total.append(dict(kW=k,ft=x['ft'],delta=x['delta_C'],prev=y['fuel_kg_h'],now=x['fuel_kg_h'],change=100*(x['fuel_kg_h']/y['fuel_kg_h']-1),previous_PR=y['PRc'],PR=x['PRc'],T4_old=y['T4_K'],T4=x['T4_K'],SFC=x['fuel_kg_h']*1000/k))
 save(p/'thermal.csv',wall);save(p/'stations.csv',stations)
 if k==200:
  print(stations[-1])
  for data,keys in [(total,['change']),(wall,['metal_K','weak_K']),(stations,['Mrel','M2','M3','low_edge_pct','high_edge_pct','flow_error_pct','PR_error_pct','eta_error_pp'])]:
   for a in keys:print(a,min(r[a] for r in data),max(r[a] for r in data))
save('comparison.csv',total)
