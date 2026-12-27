# reads the systems data and scales it to TG200 size. The routes there already carry everything moved for the 3D model;
# R holds what this drawing still changes. python3 routes_r3.py IN.json SCALE OUT.json
import json,sys
R={
}
def load(path,S):
    d=json.load(open(path));u=lambda p:[round(v/S,3) for v in p]
    for c in d['components']: c['centre']=u(c['centre']);c['size']=u(c['size'])
    for l in d['lines']:
        l['od']=round(l['od']/S,2);l['changed']=l['tag'] in R;l['points']=[list(p) for p in R[l['tag']]] if l['tag'] in R else [u(p) for p in l['points']]
    if 'externals' in d:                          # Revision 4: the design data already holds the routes as drawn
        return d
    e=next(c for c in d['components'] if c['tag']=='exciter_1')   # lead ends on the face of the box
    next(l for l in d['lines'] if l['tag']=='ignition_lead_1')['points'][-1][1]=round(e['centre'][1]-e['size'][1]/2-.05,3)
    for s in d['sensors']:
        if isinstance(s.get('x'),(int,float)): s['x']=round(s['x']/S,3)
    return d
if __name__=='__main__':json.dump(load(sys.argv[1],float(sys.argv[2])),open(sys.argv[3],'w'),indent=1)
