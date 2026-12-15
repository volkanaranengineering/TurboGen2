"""Hold all six annuli fixed. Replay with actual temperature ratio and fuel fraction."""
from meanline import *
def nums(path):
 return [{n:float(v) for n,v in a.items()} for a in read(path)]
def evaluate(t,x,label):
 T=x['T4_K'];TC=x['T3_K'];air=x['air_kg_s'];fuel=x['fuel_kg_h']/3600
 W=air+fuel;pt=x['PRc']*x['pa']*.96;speed=x['rpm']/t.n
 t.T=T;t.tc=TC;t.p=pt;t.cool=[v*air/W for v in splits];t.w=W
 sim=t.operating(x['PRt'],speed,True);rows=[]
 multiplier=W/t.last[-1]['flow']
 for i,r in enumerate(t.last):
  area=r['area_m2'];coef=cos(radians(r['exit_deg']))
  # Exit heat-transfer proxy based on row-relative mass flux. Rotor uses relative total temperature.
  G=r['flow']*multiplier/(.94*area*coef)
  wet=2.5*r['count']*r['axial_chord_mm']*r['span_mm']*1e-6
  u=t.u*speed*(i%2)
  tg=r['Tin_K']+(u*u-2*u*r['Ctheta_in'])/(2*cp)
  wc=air*splits[i]
  def solve(st,film,util):
   H=st*G*cp*wet;C=util*wc*1030
   taw=tg-film*(tg-TC);tm=(taw*H+C*TC)/(H+C)
   q=C*(tm-TC)
   assert abs(q-H*(taw-tm))<1e-6
   return tm,q,H,C
  tm,q,h,c=solve(.003,.25,.65)
  weak=solve(.004,.15,.55)[0];strong=solve(.002,.35,.75)[0]
  ef=1-(922-TC)*(h+c)/(h*(tg-TC))
  # Approximate total metering area using an ideal-air nozzle and 0.70 discharge coefficient.
  pfeed=pt/.96*.98;back=r['static_kPa']*1000;gc=1.4
  assert back<pfeed
  mr=min(1,sqrt(2/(gc-1)*((pfeed/back)**((gc-1)/gc)-1)))
  j=.70*pfeed/sqrt(TC)*sqrt(gc/R)*mr*(1+.2*mr**2)**(-3)
  rows.append(dict(case=label,ft=x['ft'],delta_C=x['delta_C'],row=r['row'],flow_kg_s=wc,gas_K=tg,coolant_K=TC,
    metal_K=tm,weak_K=weak,strong_K=strong,heat_W=q,UA_W_K=h,capacity_W_K=c,min_film=max(0,ef),feed_bar=pfeed/1e5,
    static_bar=back/1e5,meter_mm2=wc/j*1e6,Mach=r['Mach'],inc_deg=r['incidence'],flow_diff_pct=(1/multiplier-1)*100,eta_diff_pp=(sim['eta']-x['etaT'])*100))
 return rows
def pressure(ft):
 p=[14.696,12.228,10.108,8.297,6.759];i=min(int(ft/5000),3)
 return (p[i]+(ft/5000-i)*(p[i+1]-p[i]))*6894.757
if __name__=='__main__':
 for k in [200,400]:
  t=Turbine(k);rows=[];grid=nums(t.out/'envelope.csv')
  for x in grid:
   x['pa']=pressure(x['ft'])
   rows+=evaluate(t,x,'steady')
  assert len(rows)==630
  save(t.out/'thermal.csv',rows)
  for i in range(6):
   a=rows[i::6];v=max(a,key=lambda x:x['metal_K'])
   print(k,v['row'],v['ft'],v['delta_C'],*[round(v[f],3) for f in ('metal_K','weak_K','strong_K','min_film','meter_mm2')])
  print('max mismatch',*[max(abs(x[f]) for x in rows) for f in ['flow_diff_pct','eta_diff_pp','Mach','inc_deg']])
  print('limits',sum(max(r['metal_K'] for r in rows[i:i+6])<=922 for i in range(0,len(rows),6)))

