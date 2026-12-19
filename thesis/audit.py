"""Independent arithmetic checks on the archived revision. No solver calls."""
from pathlib import Path
import os,csv,json,math
os.chdir(Path(__file__).resolve().parent)
def data(p):
 with open(Path('..')/p,encoding='utf-8-sig') as f:
  return [{k:num(v) for k,v in row.items()} for row in csv.DictReader(f)]
def num(v):
 try:return float(v)
 except ValueError:return v
def keyed(p):
 z=data(p)
 r={(v['ft'],v['delta_C']):v for v in z}
 assert len(z)==len(r)==105 and set(r)=={(i*1000,j*10) for i in range(21) for j in range(-2,3)}
 return r
def save(name,r):
 with open(name,'w',newline='') as f:
  w=csv.DictWriter(f,list(r[0]));w.writeheader();w.writerows(r)
K=[200,400];paired=[];runs=[];hist=[];balance=[]
for k in K:
 p=f'refined/TG{k}/'
 assert Path('../'+p+'map.csv').read_bytes()==Path(f'../aero/TG{k}/map.csv').read_bytes()
 base=keyed(f'compressor/TG{k}/envelope.csv');new=keyed(p+'envelope.csv');fix=keyed(p+'fixed_results.csv')
 assess={(x['ft'],x['isa']):x for x in data(p+'assessment.csv')}
 for key,v in new.items():
  b=base[key];f=fix[key];a=assess[key]
  assert b['valid']==v['valid']==f['valid']==1 and abs(v['DC_kW']-k)<1e-5
  assert abs(a['margin']-100*((1+a['flow_pct']/100)*(1+a['pressure_pct']/100)-1))<1e-6
  prev=b['fuel_kg_h'];nom=v['fuel_kg_h'];fixed=f['fuel_kg_h']
  paired.append(dict(kW=k,ft=key[0],ISA=key[1],previous=prev,refined=nom,fixed=fixed,saving=100*(1-nom/prev),retained=100*(1-fixed/prev),Cp_gain=a['Cp']-a['old_Cp'],margin=a['margin'],stress=a['stress'],pressure=a['pressure_pct'],T4=v['T4_K'],T3=v['T3_K'],PR=v['PRc'],PRt=v['PRt'],air=v['air_kg_s'],flow_res=v['flow_residual']))
 for stage in ['baseline','final','aero','compressor','refined']:
  st=data(f'{stage}/TG{k}/steady.csv')
  def point(ft,dt):return next(x for x in st if (x['ft'],x['delta_C'],x['load_frac'])==(ft,dt,1))
  hist.append(dict(kW=k,stage=stage,sea=point(0,0)['fuel_kg_h'],hot=point(20000,20)['fuel_kg_h'],sea_mean=sum(point(0,i)['fuel_kg_h'] for i in [-20,0,20])/3))
 D=json.loads(Path(f'../final/TG{k}/design.json').read_text())['D']
 assert len(st)==19
 for v in st:
  n=v['rpm']/D['N_rpm'];aux=(D['parasitic_N2_W']*n**2+D['parasitic_N3_W']*n**3)/1000
  err=(v['Pt_kW']-v['Pc_kW']-v['shaft_kW']-aux)*1000
  assert abs(err)<.1 and v['valid']==1
  balance.append(dict(kW=k,ft=v['ft'],ISA=v['delta_C'],fraction=v['load_frac'],aux_kW=aux,residual_W=err))
 for u in data('refined/duty.csv'):
  if u['kW']!=k:continue
  d=p+u['tag']+'/'
  flags=json.loads(Path('../'+d+'checks.json').read_text())
  assert all(v for key,v in flags.items() if key!='atmosphere')
  tr=data(d+'trajectory.csv');mar=data(d+'margins.csv');cool=data(d+'cooling.csv')
  assert len(tr)==len(mar)==len(cool)==u['samples']
  assert all(a['time_s']==b['time_s']==c['time_s'] for a,b,c in zip(tr,mar,cool))
  assert abs(min(x['margin'] for x in mar)-u['minimum'])<1e-7
  runs.append(dict(**u,return_err=max(abs(x['W5_kg_s']-x['W4_kg_s']-x['cooling_kg_s']) for x in cool),tracking_W=max(abs(x['load_W']-x['request_W']) for x in tr),end_pct=abs(tr[-1]['rpm']/tr[0]['rpm']-1)*100))
assert len(runs)==12 and sum(x['atm'] for x in runs)==6
if __name__=='__main__':
 for name,r in [('paired',paired),('history',hist),('balance',balance),('runs',runs)]:save(name+'.csv',r)
 for r,keys in [(paired,['saving','retained','Cp_gain','flow_res','T3','air']),(runs,['tracking_W','return_err','end_pct']),(balance,['residual_W'])]:
  for key in keys:print(key,min(x[key] for x in r),max(x[key] for x in r))
 print('fixed reversals',sum(x['retained']<0 for x in paired))
 print('paired discrepancy',max(abs(a['refined']*2-b['refined']) for a,b in zip(paired,paired[105:])))
