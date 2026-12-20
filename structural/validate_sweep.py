"""Audit the saved histories without rerunning the search."""
from model import read,save
from math import sqrt
def rows(name):
 def value(s):
  try:return float(s)
  except ValueError:return s
 return [{q:value(v) for q,v in r.items()} for r in read(name+'.csv')]
def subset(data,**keys):return [r for r in data if all(r[t]==v for t,v in keys.items())]
def largest(data,key):return max(x[key] for x in data)
def least(data,key):return min(x[key] for x in data)
nom=rows('transient_results');cases=rows('sensitivity');hist=rows('sweep_history')
picks=rows('bearing_selection');dwell=rows('dwell_check');search=rows('bearing_grid')
adverse=subset(cases,config='adverse')
assert len(search)==280 and len(adverse)==432 and len(nom)==48
assert max(abs(r['difference_pct']) for r in dwell)<.3
for p in picks:
 entries=subset(search,kW=p['kW'],module=p['module'])
 assert p['usage']==min(r['usage'] for r in entries if r['sep_pct']>=15)
errors=[];bounds=[]
for row in subset(nom,config='selected'):
 keys={t:row[t] for t in ['kW','module','ramp','station']}
 q=subset(cases,**keys);a=subset(q,config='adverse')
 for test in ['grid','half','fine','modal']:
  r,=subset(q,config=test)
  errors.append(dict(**keys,case=test,delta_peak_um=abs(r['peak_um']-row['peak_um']),delta_gap_um=abs(r['min_um']-row['min_um'])))
 station=row['station'];k=row['kW']
 if station=='C':slope=.009*215.8665876064*sqrt(k/200)/2
 elif station.startswith('R'):slope=.014*subset(rows('blades'),kW=k,row=station)[0]['tip_mm']/2
 else:slope=0
 gap=least(a,'min_um')
 bounds.append(dict(**keys,nominal_um=row['min_um'],stress_um=gap,case_um_per_K=slope,extra100K_um=gap-100*slope if slope else '',additional_K_to_contact=gap/slope if slope else ''))
assert least(bounds,'stress_um')>0
assert largest(subset(errors,case='fine'),'delta_peak_um')<.05
assert largest(subset(errors,case='modal'),'delta_peak_um')<.05
save('transient_accuracy',errors);save('clearance_bounds',bounds)
if __name__=='__main__':
 for k in [200,400]:
  for m in ['Core','PMA']:
   z=subset(bounds,kW=k,module=m)
   if m=='Core':print(k,least(z,'extra100K_um'),least(z,'additional_K_to_contact'))
 for t in ['fine','modal','grid']:print(t,largest(subset(errors,case=t),'delta_peak_um'))
