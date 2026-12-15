from build import *
for k in (200,400):
 p=Path(f'TG{k}')
 for i,(sl,ld) in enumerate([(.91,.214),(.89,.214),(.93,.214),(.91,.264)]):
  save(p/f'variant{i}.csv',[solve(k,n/100,1+j/10,sl,ld) for n in range(84,107,2) for j in range(21)])
 m=(Path('../aero')/p/'loss_batch.m').read_text().replace('loss_batch','variant_batch').replace('[0 .03 .06]','0:3')
 m=m.replace('M.HPT.EffArray=M.HPT.EffArray-delta;',"""a=readtable(sprintf('variant%d.csv',delta));
  M.HPC.EffArray=reshape(a.eta,21,12)';
  M.HPC.PRArray=reshape(a.PR,21,12)';""").replace('eta_drop','variant').replace('c.etaT','c.etaC c.PRc c.Rline').replace("'etaT'","'etaC','PRc','Rline'")
 (p/'variant_batch.m').write_text(m)
