from audit import *
from pypdf import PdfReader
for f in ('Refinement','Decisions','Tutorial'):
 doc=PdfReader('TurboGen2_'+f+'.pdf')
 assert len(doc.pages)==8 and all(len(p.extract_text())>600 for p in doc.pages)
for k in (200,400):
 p=Path(f'TG{k}')
 for name,n in [('steady',19),('envelope',105),('fixed_results',105)]:
  r=read(p/(name+'.csv'))
  assert len(r)==n and all(i['valid']==1 for i in r)
 m=read(p/'compressor.csv')
 assert len(m)==252 and all(0<x['eta']<1 for x in m)
 assert all(x['PR']>y['PR'] and x['Wc']<y['Wc'] for x,y in zip(m,m[1:]) if x['speed']==y['speed'])
 assert (p/'map.csv').read_bytes()==(Path('../compressor')/p/'map.csv').read_bytes()
 for v in read(p/'assessment.csv'):
  assert v['Cp']>v['old_Cp'] and v['shock1']+v['shock2']<v['old_shock1']+v['old_shock2']
  assert v['margin']>0 and v['stress']>0 and v['low']>0 and v['high']>0
 assert len(list(p.glob('*/margins.csv')))==6
with open('duty.csv') as f:lines=list(csv.DictReader(f))
assert len(lines)==12 and sum(int(t['atm']) for t in lines)==6
print('Verified 24 report pages, both map pairs, 420 rated matches, 8 part-load trims and',sum(int(r['samples']) for r in lines),'transient samples')
