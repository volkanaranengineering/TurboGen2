from build import *
from bisect import bisect_right
def read(p):
 with open(p,encoding='utf-8-sig') as f:return [{n:float(v) for n,v in r.items()} for r in csv.DictReader(f)]
best=read('candidates.csv')[0];a=tuple(list(best.values())[:6])
def interp(curve,s,key):
 i=min(10,max(0,bisect_right([v['speed'] for v in curve],s)-1))
 u=(s-curve[i]['speed'])/.02
 assert -1e-6<=u<=1.000001
 return (1-u)*curve[i][key]+u*curve[i+1][key]
def margin(curve,s,w,pr):
 wp=interp(curve,s,'Wc');pp=interp(curve,s,'PR')
 return 100*(pp*w/(pr*wp)-1)
def audit(k):
 d=Path(f'TG{k}');prev=Path('../compressor')/d
 assert (prev/'map.csv').read_bytes()==(d/'map.csv').read_bytes()
 b=read(d/'peaks.csv');b0=[peak(k,x['speed'],old,True) for x in b]
 strict=[peak(k,x['speed'],a,False,.36) for x in b]
 save(d/'peak_sensitivity.csv',strict)
 # Direct grid search independently checks the extremum finder.
 cross=[]
 for x in b:
  s=x['speed']
  vals=[stage(k,s,2+(i/1000-1)/.12,a) for i in range(550,1001)]
  v=max(vals,key=lambda r:r['PR'])
  assert abs(v['Wc']/x['Wc']-1)<.001 and abs(v['PR']/x['PR']-1)<1e-5
  cross.append(dict(speed=s,peakW=x['Wc'],gridW=v['Wc'],peakPR=x['PR'],gridPR=v['PR']))
 save(d/'crosscheck.csv',cross)
 y=read(prev/'envelope.csv');z=read(d/'envelope.csv')
 assert len(y)==len(z)==105
 rows=[]
 for v,t in zip(y,z):
  assert v['valid']==t['valid']==1 and (v['ft'],v['delta_C'])==(t['ft'],t['delta_C'])
  s=t['C_Nc'];p=stage(k,s,v['Rline'],old,True);u=stage(k,s,t['Rline'],a)
  d0=stage(k,s,t['Rline'],a,True)
  rows.append(dict(kW=k,ft=t['ft'],isa=t['delta_C'],s=s,w=u['Wc'],oldW=p['Wc'],PR=t['PRc'],prevPR=v['PRc'],eta=t['etaC'],oldeta=v['etaC'],fuel=t['fuel_kg_h'],prev=v['fuel_kg_h'],saving=100*(1-t['fuel_kg_h']/v['fuel_kg_h']),T4=t['T4_K'],prevT4=v['T4_K'],PRt=t['PRt'],Tnc=t['T_Nc'],margin=margin(b,s,u['Wc'],t['PRc']),pressure_pct=100*(interp(b,s,'PR')/t['PRc']-1),flow_pct=100*(u['Wc']/interp(b,s,'Wc')-1),old_margin=margin(b0,s,p['Wc'],v['PRc']),stress=margin(strict,s,u['Wc'],t['PRc']),low=100*(u['Wc']/(2.18*k/200*s*.88)-1),high=100*(2.18*k/200*s*1.155/u['Wc']-1),Cp_fixed=d0['Cp'],**{prefix+f:z1[f] for prefix,z1 in [('',u),('old_',p)] for f in ('Mrel','M2','M3','Cp','shock1','shock2','loss','alpha2','Cm2','Cu2','beta1','C1','Cr3','Cu3')}))
 save(d/'assessment.csv',rows)
 print(k,[(key,round(min(r[key] for r in rows),4),round(max(r[key] for r in rows),4)) for key in ['saving','margin','old_margin','stress','low','high','alpha2','T4','PRt','Tnc']])
 print('improved Cp/shock',sum(r['Cp']>r['old_Cp'] for r in rows),sum(r['shock1']+r['shock2']<r['old_shock1']+r['old_shock2'] for r in rows))
 return rows
if __name__=='__main__':save('comparison.csv',audit(200)+audit(400))

