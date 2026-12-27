"""part mass table from the complete model: masses.py OUT.csv"""
import json,re,base64,sys,numpy as np,csv
P='/home/user/x_closed/';d=json.load(open(P+'built.json'));D=lambda s,t:np.frombuffer(base64.b64decode(s),t);F=dict(re.findall(r'use (\w+) = part\("(\w+)\.part"',open(P+'project/main.asm.txt').read()));R={}
for b in d['bodies']:
    n=re.sub(r'\[.*','',b['id'].split('#')[1]);f=F.get(n,n);s=d['shapes'][b['shape']];M=np.array(b['matrix'],float).reshape(4,4).T
    v=D(s['positions'],'<f4').reshape(-1,3).astype(float);T=v[D(s['indices'],'<u4').reshape(-1,3)];w=v@M[:3,:3].T+M[:3,3]
    r=R.setdefault(f,[b['material'],0,0,set(),w.min(0),w.max(0)]);r[1]+=abs(np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])).sum()/6);r[2]+=b['grams'];r[3].add(b['id']);r[4]=np.minimum(r[4],w.min(0));r[5]=np.maximum(r[5],w.max(0))
with open(sys.argv[1],'w',newline='') as h:
    O=csv.writer(h);O.writerow('file,title,material,volume_mm3,mass_kg_each,count,mass_kg_total,x_min,y_min,z_min,x_max,y_max,z_max'.split(','))
    for f in sorted(R):
        m,V,g,c,a,b=R[f];k=len(c);x=re.search(r'part "([^"]*)"',open(P+f'project/{f}.part.txt').read());O.writerow([f+'.part.txt',x.group(1) if x else f,m,round(V/k,1),round(g/k/1000,5),k,round(g/1000,4),*np.round(a,1),*np.round(b,1)])
