"""Core and PMA rotor critical speeds with version 1 parts. Timoshenko beam as structural/dynamics.py, FE-mesh mass slices."""
import numpy as np,json
from math import *
from rotor_fe import mesh,drum_poly
from impeller_fe import poly as imp_poly,hub
def slices(p,rho,x0,size,step=6.):
    m=mesh(p,size);P=m.p[:,m.t];c=P.mean(1);A=abs((P[0,1]-P[0,0])*(P[1,2]-P[1,0])-(P[0,2]-P[0,0])*(P[1,1]-P[1,0]))/2
    dm=2*pi*c[0]*A*rho*1e-9;out={}
    for q,r,z in zip(dm,c[0],c[1]+x0):
        k=min(880,round(z/step)*step);o=out.setdefault(k,[0,0,0]);o[0]+=q;o[1]+=q*r*r*1e-6;o[2]+=q*(r*r/2+(z-k)**2)*1e-6
    return [(k,*v) for k,v in sorted(out.items())]
def core(s,tun=(60,46)):
    g=s**3
    it=[(x,m,j,d) for x,m,j,d in slices(drum_poly(1.5),8220,691,3.)+slices(imp_poly(1.5),4540,442,2.5)]
    posts=[(691,.62,.0694,.0762),(747,.61,.0675,.0846),(803,.68,.0628,.0868)] # posts and roots kg, radius; blade cg radius
    for (x,mp,rp,rb),mb in zip(posts,(.237,.344,.541)):
        J=mp*rp*rp+mb*{691:.0832,747:.0855,803:.0855}[x]**2*1.01;it.append((x,mp+mb,J,J/2))
    it.append((428,.60,.60*.062**2,.60*.062**2/2+.60*.016**2))            # impeller blades
    it+= [(515,.12,2e-5,2e-4),(543,.157,5e-5,3e-5),(340,.12,1e-5,1e-4),(648,.17,.17*.040**2,1.4e-4)]               # stretch bolts, flange bolts
    it.append((302,.45,.45*(.042**2+.019**2)/2,2.5e-4))
    E=lambda x:200e9
    #  x0,x1,D,H,E,rho (rho=0 where mass comes from the FE mesh)
    seg=[(302,370,35,20,200e9,7850),(370,390,38,14,105e9,0),(390,398,42,0,105e9,0),(398,416,50,0,105e9,0),(416,454,64,0,105e9,0),(454,472,62,0,105e9,0),(472,490,60,14,105e9,0),
     (490,645,*tun,195e9,7850),(645,651,98,46,195e9,7850),(651,657,98,56,170e9,0),(657,674,66,56,170e9,0),(674,708,100,0,168e9,0),(708,730,66,56,165e9,0),(730,764,100,0,168e9,0),(764,783,66,56,168e9,0),(783,823,100,0,170e9,0),(823,832,39,0,175e9,0),(832,881,35,18,185e9,0)]
    return seg,it,[351,862]
def pma(s):
    k=200*s*s;import alternator as a;r=a.size(round(k),538);g=r['geom'];d=g['ri']*2e3/s;L=g['L']*1e3/s
    m=r['rotor_kg']/s**3;J=r['J_kgm2']/s**5
    seg=[(0,134-L/2,d,.45*d,200e9,7850),(134-L/2,134+L/2,d*1.35,.45*d,200e9,7850*0+7850*.55),(134+L/2,290,d,.45*d,200e9,7850)]
    it=[(134+L*(i-3.5)/8,m/8,J/8,J/16+m/8*(L/8e3)**2/12) for i in range(8)]+[(290,.45,.45*(.042**2+.019**2)/2,2.5e-4)]
    sup=[32,236];return seg,it,sup
def critical(model,rate,s,h=5.,full=False):
    seg,it,sup=model
    ends=sorted({x for q in seg for x in q[:2]}|set(sup)|{i[0] for i in it});xs=[ends[0]]
    for a,b in zip(ends,ends[1:]):xs+=list(np.linspace(a,b,max(1,ceil((b-a)/h))+1)[1:])
    xs=np.array(xs);N=2*len(xs);K,M,G=np.zeros((3,N,N));mt=0
    for i in range(len(xs)-1):
        L=(xs[i+1]-xs[i])*s/1e3;c=(xs[i]+xs[i+1])/2;_,_,D,H,E,rho=next(q for q in seg if q[0]<=c<=q[1])
        D,H=D*s,H*s;A=pi*(D**2-H**2)/4e6;I=pi*(D**4-H**4)/64e12;ph=12*E*I/(.8*(E/2.6)*A*L*L);sl=slice(2*i,2*i+4)
        K[sl,sl]+=E*I/(1+ph)/L**3*np.array([[12,6*L,-12,6*L],[6*L,(4+ph)*L*L,-6*L,(2-ph)*L*L],[-12,-6*L,12,-6*L],[6*L,(2-ph)*L*L,-6*L,(4+ph)*L*L]])
        for j in(0,1):
            ix=np.ix_([2*i+j,2*i+2+j],[2*i+j,2*i+2+j]);q=rho*(I if j else A)*L/6*np.array([[2,1],[1,2]]);M[ix]+=q
            if j:G[ix]+=2*q
        mt+=rho*A*L
    for x,m,jp,jd in it:
        i=2*np.argmin(abs(xs-x));M[i,i]+=m*s**3;M[i+1,i+1]+=jd*s**5;G[i+1,i+1]+=jp*s**5;mt+=m*s**3
    for x in sup:i=2*np.argmin(abs(xs-x));K[i,i]+=rate*s
    M+=np.eye(N)*1e-12
    if full:return K,M,G,xs,sup
    B=np.linalg.inv(np.linalg.cholesky(K));u=np.linalg.eigvalsh(B@(M-G)@B.T)[::-1]
    J=G.trace() # includes 2:1 consistent halves for shafts
    cr=30/pi/np.sqrt(u[u>0][:3]);return cr,mt
def response(model,rate,c,s,at,rpms,h=5.):
    """1x response (um, 0-peak, worst node; bearing force N) to G2.5-type unbalance at one plane"""
    K,M,G,xs,sup=critical(model,rate,s,h,True);mt=critical(model,rate,s,h)[1];S=np.zeros_like(K)
    for x in sup:i=2*np.argmin(abs(xs-x));S[i,i]=1
    U=mt*2.5e-3/(45000/s*pi/30);p=2*np.argmin(abs(xs-at));out=[]
    for n in rpms:
        w=n*pi/30;f=np.zeros(len(K));f[p]=U*w*w;u=np.linalg.solve(K+1j*w*c*s*S-w*w*(M-G),f)
        out.append((abs(u[::2]).max()*1e6,max(abs((rate*s+1j*w*c*s)*u[2*np.argmin(abs(xs-x))]) for x in sup)))
    return np.array(out),U
if __name__=='__main__':
    for k in(200,400):
        s=sqrt(k/200);N=45000/s
        for nm,mod,ats in(('core',core(s),(435,691,803)),('pma',pma(s),(134,290))):
            for rate in((3.5e7,4e7,4.5e7) if nm=='core' else (1.5e7,)):
                f,mt=critical(mod,rate,s);line=[round(float(x)/N,3) for x in f]
                R=[]
                for c in(1000,6000,30000):
                    r=np.linspace(.1*N,1.1*N,81);z=[response(mod,rate,c,s,a,r)[0] for a in ats];band=(r>=.9*N)
                    R.append('c%d pass %.0fum/%.0fN band %.0fum/%.0fN'%(c,max(q[:,0].max() for q in z),max(q[:,1].max() for q in z),max(q[band,0].max() for q in z),max(q[band,1].max() for q in z)))
                print(k,nm,'%.1e'%rate,'crit/N',line,'m %.2f'%mt,R)
