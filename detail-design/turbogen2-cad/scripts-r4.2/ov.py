import re,sys,collections
g={}
for l in open('/tmp/overlaps.txt'):
    m=re.match(r'OVERLAP (\S+) and (\S+): (?:about )?(.*)',l)
    if not m: print(l.strip()[:200]); continue
    a,b=[re.sub(r'\[.*','',x) for x in m.groups()[:2]]
    if re.match('nozzle_ring',a) and re.match('vane',b): continue
    g.setdefault((a,b),[]).append(m[3])
for k,v in g.items(): print(*k,len(v),v[0])
