"""Compare independently measured surge onsets with the matched line at equal corrected speed."""
from audit import *
import sys
def compare(data,grid):
 if len(data)<2:raise ValueError('Supply at least two measured speed lines')
 data=sorted(data,key=lambda row:row['speed'])
 if any(not all(isfinite(v) for v in row.values()) or not(0<row['speed'] and row['Wc']>0 and row['PR']>1 and row['Wc_unc']>=0 and 0<=row['PR_unc']<row['PR']-1) for row in data):raise ValueError('Check measurements and absolute uncertainties')
 speeds=[r['speed'] for r in data]
 if len(set(speeds))!=len(speeds):raise ValueError('Resolve repeat tests first')
 result=[]
 for x in grid:
  s=x['s']
  if not speeds[0]<=s<=speeds[-1]:raise ValueError('Measured curve does not bracket operating speeds')
  i=min(len(data)-2,bisect_right(speeds,s)-1)
  f=(s-speeds[i])/(speeds[i+1]-speeds[i])
  def at(n):return data[i][n]*(1-f)+data[i+1][n]*f
  def sm(p,w):return 100*(x['w']*p/(x['PR']*w)-1)
  result.append(dict(ft=x['ft'],isa=x['isa'],model_pct=x['margin'],measured_boundary_pct=sm(at('PR'),at('Wc')),conservative_pct=sm(at('PR')-at('PR_unc'),at('Wc')+at('Wc_unc'))))
 return result
if __name__=='__main__':
 k=int(sys.argv[1]);assert k in (200,400)
 d=Path(f'TG{k}')
 out=compare(read(sys.argv[2]),read(d/'assessment.csv'))
 save(d/'measured_comparison.csv',out)
 print('Minimum with boundary uncertainties',min(v['conservative_pct'] for v in out))
