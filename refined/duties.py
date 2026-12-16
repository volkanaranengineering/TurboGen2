"""Assess every transient sample with equal-speed boundaries."""
from audit import *
summary=[]
for k in (200,400):
 p=Path(f'TG{k}');b=read(p/'peaks.csv');c=read(p/'peak_sensitivity.csv')
 for tag in ['0_-20_2.5ms','0_0_2.5ms','0_20_2.5ms','20000_-20_2.5ms','hot_2.5ms','hot_1.25ms']:
  d=p/tag;tr=read(d/'trajectory.csv');prev=read(Path('../compressor')/d/'trajectory.csv')
  checks=json.loads((d/'checks.json').read_text())
  assert all(v for n,v in checks.items() if n!='atmosphere'),checks
  points=[]
  for t in tr:
   w=t['Wc'];s=t['C_Nc'];pr=t['C_PR'];q=w/(s*2.18*k/200)
   assert .88<=q<=1.155
   v=margin(b,s,w,pr);h=margin(c,s,w,pr)
   points.append(dict(time_s=t['time_s'],Wc=w,speed=s,PR=pr,margin=v,stress=h,q=q))
  save(d/'margins.csv',points)
  worst=min(points,key=lambda x:x['margin'])
  summary.append(dict(kW=k,tag=tag,peak=max(x['T4_K'] for x in tr),previous=max(x['T4_K'] for x in prev),rpm_pct=max(abs(x['rpm']/tr[0]['rpm']-1)*100 for x in tr),bus_pct=max(abs(x['bus_V']/(k*2)-1)*100 for x in tr),minimum=worst['margin'],time=worst['time_s'],stress=min(x['stress'] for x in points),atm=int(checks['atmosphere']),samples=len(tr)))
save('duty.csv',summary)
