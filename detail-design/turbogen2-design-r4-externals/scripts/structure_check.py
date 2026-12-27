"""structure against pipes, looms, boxes and engine; loads and masses of the upper deck and frames"""
import numpy as np,systems as Y,externals as X
from math import *
from route_check import P,body,arms
from export import dist_box,surface
RHO={X.AL:2810,X.TI:4430,'321 stainless steel':7900}
import re
def geom(s):
    """-> list of (points, radius) for struts or box dict"""
    if 'plate' in s:a=s['plate'];return dict(shape='box',centre=[(a[0]+a[1])/2,(a[2]+a[3])/2,(a[4]+a[5])/2],size=[a[1]-a[0],a[3]-a[2],a[5]-a[4]],axis=None)
def strut(s):
    m=[float(v) for v in re.findall(r'[\d.]+',s['section'])];return np.array(s['start'],float),np.array(s['end'],float),max(m[:2] if 'x' in s['section'] else m[:1])/2
def seg(Q,a,b):
    t=np.clip(((Q-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(Q-a-t[:,None]*(b-a),axis=1)
def run():
    bad=[];L=[(q['tag'],P(q),q['od']/2) for q in X.lines(Y)];B=X.comps(Y)+[dict(X.RECT,shape='box',axis=None)]
    for s in X.STRUCT:
        g=geom(s)
        if g and s['tag']!='deck_sheet':
            for t,Q,r in L:
                d=dist_box(Q,g)-r
                if d.min()<2:bad.append((s['tag'],t,round(float(d.min()),1),Q[d.argmin()].round().tolist()))
            S=surface(g);rad=np.hypot(S[:,1],S[:,2])-body(S);k=rad.argmin()
            if rad.min()<-.3:bad.append((s['tag'],'ENGINE',round(float(rad.min()),1),S[k].round().tolist()))
            if arms(S,1)<0:bad.append((s['tag'],'MOUNT ARM'))
            for b in B:
                d=min(dist_box(S,b).min(),dist_box(surface(b),g).min())
                if d<=0 and b['tag'] not in s.get('joins',''):bad.append((s['tag'],'BOX '+b['tag'],round(float(d),1)))
        elif 'start' in s:
            a,b,r0=strut(s);wx=1.5 if 'blade' in s['section'] else r0
            for t,Q,r in L:
                near=abs(Q[:,0]-(a[0]+b[0])/2)<max(abs(a[0]-b[0])/2,0)+wx+r+2
                if near.any() and (seg(Q,a,b)[near]).min()<r0+r+2:bad.append((s['tag'],t,round(float(seg(Q,a,b)[near].min()-r0-r),1),Q[near][seg(Q,a,b)[near].argmin()].round().tolist()))
            n=np.linspace(0,1,9)[1:-1,None]*(b-a)+a
            for q in B:
                if dist_box(n,q).min()<=wx-.1:bad.append((s['tag'],'BOX '+q['tag'],round(float(dist_box(n,q).min()-wx),1)))
    return bad
def mass():
    m={}
    for s in X.STRUCT:
        r=RHO.get(s['material'],1500)
        if 'mass_kg' in s:v=s['mass_kg']
        elif s['tag']=='deck_sheet':a=s['plate'];A=(a[1]-a[0])*(a[3]-a[2])-sum((o['x'][1]-o['x'][0])*(o['y'][1]-o['y'][0]) for o in s['openings']);v=A*s['t']*r/1e9
        elif s['shape'] in('box','channel'):a=s['plate'];d=sorted((a[1]-a[0],a[3]-a[2],a[5]-a[4]));v=2*(d[0]+d[1])*(1 if s['shape']=='box' else .75)*s['t']*d[2]*r/1e9
        elif s['shape']=='sheet':a=s.get('plate');v=(sorted((a[1]-a[0],a[3]-a[2]))[0]*sorted((a[1]-a[0],a[3]-a[2]))[1] if a else 60*110)*s['t']*r/1e9
        elif s['shape']=='strut':
            a,b,_=strut(s);l=np.linalg.norm(b-a);q=s['section'];n=[float(v) for v in re.findall(r'[\d.]+',q)]
            A=pi*(n[0]-n[1])*n[1] if 'dia tube' in q else 4*(n[0]-n[2])*n[2] if 'x 1.5 tube' in q else n[0]*n[1] if 'x' in q else pi*n[0]**2/4;v=A*l*r/1e9+(.02 if r>2000 else 0)
        else:v=.06
        m[s['tag']]=v
    return m
def loads():
    """6 g with factor 1.5, deck as two simply supported beams with overhang, stations x -20, 252, 363"""
    g=6*9.81*1.5;E=71e3;b,h,t=24,36,1.6;I=(b*h**3-(b-2*t)*(h-2*t)**3)/12;W=[(12.5,120),(2.6+2.8+.8+.35,376),(3.1,376),(1.0,376)];M=sum(w for w,_ in W)
    m1=12.5*g/2*140*132/272;s1=m1*h/2/I;k=3*E*I*272/(140**2*132**2)*2;f=sqrt(k*1e3/12.5)/2/pi
    mid=M*g/2*53;s2=mid/(24*16**2/6);z=sum(w*(255-162) for w,_ in W)*g/284
    # aft base plate across the beams, simply supported at y -142 and 142; box loads at their edges (spacers)
    F=[(-150,3.1),(-40,3.1),(-15,.5),(25,.5),(65,1.55),(145,1.55)];gg=g;sp=284;I2=180*(10**3-7.6**3)/12;yy=np.linspace(-142,142,569);R=sum(w*gg*(142-u)/sp for u,w in F)
    Mo=np.array([R*(v+142)-sum(w*gg*max(v-u,0) for u,w in F) for v in yy]);d=np.cumsum(np.cumsum(Mo/(E*I2))*.5)*.5;d-=np.linspace(d[0],d[-1],len(d));PL=dict(aft_plate_stress_MPa=round(float(abs(Mo).max()*5/I2),1),aft_plate_deflection_mm=round(float(abs(d).max()),2))
    return dict(**PL,deck_load_kg=round(M,1),beam_stress_MPa=round(s1),deck_first_vertical_mode_Hz=round(f),middle_post_bending_MPa=round(s2),side_load_couple_per_beam_N=round(z),basis='6 g times 1.5, hand calculation; middle posts take all fore and aft load, front and rear posts bend with the heat growth')
if __name__=='__main__':
    [print(*b) for b in run()];m=mass();print({k:round(v,3) for k,v in m.items()});print('total',round(sum(m.values()),2),loads())
