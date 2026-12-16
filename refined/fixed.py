from build import *
a=tuple(float(x) for x in next(csv.reader(Path('candidates.csv').read_text().splitlines()[1:]))[:6])
for k in (200,400):
 p=Path(f'TG{k}')
 save(p/'fixed_loss.csv',[stage(k,i/100,1+j/10,a,True) for i in range(84,107,2) for j in range(21)])
 s=(Path('../compressor')/p/'variant_batch.m').read_text().replace('variant_batch','fixed_batch').replace('0:3','1').replace("sprintf('variant%d.csv',delta)","'fixed_loss.csv'").replace('for alt=0:5000:20000','for alt=0:1000:20000').replace('[-20 0 20]','-20:10:20').replace('sensitivity.csv','fixed_results.csv').replace('2 15 17 30 32 45','3 105')
 (p/'fixed_batch.m').write_text(s)

