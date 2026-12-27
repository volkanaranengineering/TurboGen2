"""Clamp points for every line. Each span is treated as pinned; see span_ok for the rule."""
import json,numpy as np,systems as Y,externals as X
from math import *
from pathlib import Path
from route_check import P
FULL,SLOW=750.,450.          # 1/s; slowest steady speed 60% is assumed
def window(q):
    d,t=q['od']/1e3,q['wall']/1e3
    if not t:return None,.20 if q['od']<10 else .25   # looms: 200 to 250 mm
    al='alumin' in q['material'];E,rs=(71e9,2700) if al else (193e9,7900);rf=dict(oil=950,fuel=800,cooling=1070).get(q['system'],1.2);di=d-2*t
    I=pi/64*(d**4-di**4);m=rs*pi/4*(d*d-di*di)+rf*pi/4*di*di;c=pi/2*sqrt(E*I/m)
    return sqrt(c/(.8*SLOW)),sqrt(4*c/(1.1*FULL))
def supports(P):
    x,y,z=P;r=hypot(y,z);sg=1 if y>=0 else -1;o=[]
    cl=lambda v,a,b:min(max(v,a),b)
    def box(n,b):o.append((n,(cl(x,b[0],b[1]),cl(y,b[2],b[3]),cl(z,b[4],b[5]))))
    for s in X.STRUCT:
        if 'plate' in s and s['tag'].startswith(('deck','aft_base','rail','longeron','cross','bottle')):box(s['tag'],s['plate'])
    for a,b,ym in((276,284,224),(311.5,320.5,196),(334,342,224),(396,404,224),(418.5,425.5,196)):box('fuel outrigger',(a,b,84,ym,-226,-217))
    box('oil tank strap',(20,175,-90,90,-213,-212))
    for n,a,b,R in(('front_ring',-15,-8,178),('mount ring',244,260,179),('shell flange',360,372,181),('compressor case ring',428,468,190.4),('shroud',545,898,202)):
        if (n=='shroud')!=(x>491):continue   # nothing is strapped through the fire bulkhead
        yy,zz=y*R/r,z*R/r
        if n=='shroud' and abs(zz)<97:zz=copysign(97,zz);yy=copysign(sqrt(R*R-97*97),yy)   # feet stay clear of the name areas
        o.append((n,(cl(x,a,b),yy,zz)))
    return sorted((float(np.linalg.norm(np.subtract(P,p))),n,[round(v,1) for v in p]) for n,p in o)[:5]
REAR=(540,660,750)   # shared rear bracket stations, chosen with stations()
AFT={'oil_feed_core_aft':'left','vent_core_aft':'left','buffer_air_aft':'left','oil_scavenge_core_aft':'right'}
FOOT=dict(left=(82,-184.6),right=(-88.6,-181.5))
GUIDED=('oil_feed_core_aft','oil_scavenge_core_aft','buffer_air_aft')   # last 90 mm are guided inside the exhaust strut
W=lambda:[(q['tag'],P(q),q['od']/2) for q in X.lines(Y)]
def span_ok(L,lo,hi):
    """L in m. Good: both first modes clear of the running range, either stiff (first above 110% of full speed) or first below 80% of slowest and second above 110% of full"""
    return L<=hi if lo is None else L<=lo*sqrt(.8*SLOW/(1.1*FULL)) or lo<=L<=hi
def strap_hit(p,a,r,tag,ALL):
    v=np.array(a)-p;n=np.linalg.norm(v)
    if n<r+3:return []
    Q=p+np.linspace((r+1)/n,1,12)[:,None]*v
    return [t for t,S,q in ALL if t!=tag and not('contactor' in t and 'contactor' in tag) and np.linalg.norm(S-p,axis=1).min()<120 and np.linalg.norm(Q[:,None]-S[None],axis=2).min()<q+2]
def place(q,ALL,rear=REAR):
    """clamp points along one line with the least arm length that keeps every span good (dynamic programming, 5 mm steps)"""
    tag=q['tag'];pts=[np.array(p,float) for p in q['points']];S=[np.linalg.norm(b-a) for a,b in zip(pts,pts[1:])];cum=np.cumsum([0]+S);T=cum[-1]-(90 if tag in GUIDED else 0);lo,hi=window(q)
    def pt(s):k=min(int(np.searchsorted(cum,s,'right'))-1,len(S)-1);return pts[k]+(pts[k+1]-pts[k])*(s-cum[k])/S[k]
    N=[(0.,0.,None)]
    for s in np.arange(10,T-9,5):
        p=pt(s);r=hypot(p[1],p[2])
        if min(abs(s-c) for c in cum[1:-1])<q['od']*1.2+6 if len(cum)>2 else False:continue
        if r<166 and p[0]>-40 or p[0]>855 and r<200:continue
        if tag in AFT and 490<p[0]<868:
            k=[x for x in rear if x and abs(p[0]-x)<2.6]
            if not k:continue
            ap=(k[0],)+FOOT[AFT[tag]];N.append((s,5.,dict(p=p,support=f'rear_bracket_{AFT[tag]}_{k[0]}',a=ap,type='rear bracket, cushioned')));continue
        _,h,d,nm,a=min(((d+60*len(h),h,d,nm,a) for d,nm,a in supports(p) for h in [strap_hit(p,a,q['od']/2,tag,ALL)]),key=lambda v:v[0])
        N.append((s,8+.25*d+(60 if d>75 else 0)+60*len(h),dict(p=p,support=nm,a=a,type='cushioned P-clamp' if q['od']<20 else 'saddle clamp, rubber lined',hits=h)))
    N.append((T,0.,None));B=[0.]+[1e9]*(len(N)-1);F=[0]*len(N)
    for j in range(1,len(N)):
        for i in range(j):
            L=(N[j][0]-N[i][0])/1e3;c=B[i]+N[j][1]+(0 if span_ok(L,lo,hi) else 400+3000*max(0,L-hi))
            if c<B[j]:B[j]=c;F[j]=i
    j=len(N)-1;at=[]
    while j:j=F[j];at.append(j)
    at=[j for j in at[::-1] if j];g=np.diff([0]+[N[j][0] for j in at]+[T]);return [N[j][2] for j in at],g,(lo,hi),B[-1]
# clamp points as drawn (drawn_clamps.json): kept as long as they lie on the line and every span stays good
KEEP=json.load(open(Path(__file__).with_name('drawn_clamps.json')))
def along(q,p):
    c=0;b=None
    for a,e in zip(q['points'],q['points'][1:]):
        a,e=np.array(a,float),np.array(e,float);L=np.linalg.norm(e-a);t=min(max((p-a)@(e-a)/L**2,0),1);d=np.linalg.norm(a+t*(e-a)-p)
        if b is None or d<b[0]:b=(d,c+t*L)
        c+=L
    return b[1],c,b[0]
_c=None
def run():
    global _c
    if _c:return _c
    ALL=W();out=[];rep={}
    for q in X.lines(Y):
        cl,g,(lo,hi),_=place(q,ALL)
        k=[dict(c,p=np.array(c['point'],float),a=c['support_point']) for c in KEEP if c['line']==q['tag']];w=[along(q,c['p']) for c in k];T=along(q,np.array(q['points'][0],float))[1]-(90 if q['tag'] in GUIDED else 0);h=np.diff([0]+sorted(v[0] for v in w)+[T])
        if all(v[2]<1.5 for v in w) and all(span_ok(v/1e3,lo,hi) for v in h):cl,g=k,h
        else:print('placed anew:',q['tag'])
        for c in cl:out.append(dict(line=q['tag'],point=[round(float(v),1) for v in c['p']],support=c['support'],support_point=[round(float(v),1) for v in c['a']],arm_mm=round(float(np.linalg.norm(c['p']-np.array(c['a'])))-q['od']/2,1),type=c['type'],**({'strap_near':c['hits']} if c.get('hits') else {})))
        rep[q['tag']]=dict(clamps=len(cl),spans_mm=[round(float(v)) for v in g],good_span_mm=['up to %d'%(hi*1e3)] if lo is None else ['up to %d'%(lo*1e3*sqrt(.8*SLOW/(1.1*FULL))),'%d to %d'%(lo*1e3,hi*1e3)],first_mode_Hz=None if lo is None else [round(.8*SLOW*(lo*1e3/float(v))**2) for v in g],spans_outside_mm=[round(float(v)) for v in g if not span_ok(v/1e3,lo,hi)])
    assert len(rep)==len(X.lines(Y));_c=out,rep;return _c
def stations():
    ALL=W();Q=[q for q in X.lines(Y) if q['tag'] in AFT];res=[]
    for a in range(520,720,20):
        for b in range(a+60,850,20):
            for c in [0]+list(range(b+60,850,30)):res.append((sum(place(q,ALL,(a,b,c))[3] for q in Q),(a,b,c)))
    return sorted(res)[:6]
if __name__=='__main__':
    import sys
    if 'stations' in sys.argv:print(*stations(),sep='\n');sys.exit()
    o,r=run();print(len(o),'clamps',sum(len(v['spans_mm']) for v in r.values()),'spans',sum(len(v['spans_outside_mm']) for v in r.values()),'outside');[print(k,v['spans_mm'],v['good_span_mm'],v['spans_outside_mm']) for k,v in r.items() if v['spans_outside_mm']];[print(c['line'],c['point'],c['support'],c['arm_mm'],c.get('strap_near','')) for c in o if c['arm_mm']>60 or c.get('strap_near')]
