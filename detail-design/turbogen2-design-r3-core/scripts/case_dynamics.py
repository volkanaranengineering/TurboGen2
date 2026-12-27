"""Core rotor on a flexible, free engine case: alternator hung on the structural cone and bearing hub, with plates to the inlet shell.
Case is one rigid body on soft mounts; alternator, bearing hub and alternator rotor are rigid bodies on springs. Hand-estimated stiffness. TG200 sizes, SI.
Whirl coordinates: each body has y and slope (dy/dx); synchronous forward whirl with 2 percent structural loss."""
import numpy as np
from math import *
from dynamics import core,pma,critical
def build(kp,xp=(40.,320.),ks=(7.55e8,1.0e6),kc=(2.3e8,3.6e6),cage=4e7,c=6e3,ma=22.,mc=120.,km=5e6):
    """kp: total lateral stiffness of the plates between alternator and shell, N/m, split over the two stations xp"""
    K,M,G,xs,sup=critical(core(1.),0.,1.,5.,True);n=len(K);N=n+8;big=lambda A:np.pad(A,(0,8)).astype(complex)
    K,M,G=map(big,(K,M,G));C=np.zeros((N,N));H,A,R,S=n,n+2,n+4,n+6                      # hub, alternator stator, alternator rotor, case
    xo={H:351.,A:134.,R:134.,S:560.}
    def pt(b,x):
        v=np.zeros(N)
        if b is None:v[2*np.argmin(abs(xs-x))]=1
        else:v[b]=1;v[b+1]=(x-xo[b])/1e3
        return v
    def sl(b):v=np.zeros(N);v[b+1]=1;return v
    def spring(u,k,cc=0.,loss=.02):K[:]+=k*(1+1j*loss)*np.outer(u,u);C[:]+=cc*np.outer(u,u)
    mr=5.55;ms=ma-mr
    for b,m,j in((H,2.0,.004),(A,ms,ms*(.075**2/2+.2**2/12)),(R,mr,mr*(.2**2/12)),(S,mc,mc*(.25**2))):M[b,b]+=m;M[b+1,b+1]+=j
    G[R+1,R+1]+=mr*.04**2/2*1.3
    spring(pt(None,351)-pt(H,351),cage,c,0);spring(pt(None,862)-pt(S,862),cage,c,0)
    spring(pt(H,351)-pt(S,351),ks[0]);spring(sl(H)-sl(S),ks[1])
    spring(pt(H,298)-pt(A,298),kc[0]);spring(sl(H)-sl(A),kc[1])
    for x in(32,236):spring(pt(R,x)-pt(A,x),1.5e7,c,0)
    for x in xp:spring(pt(A,x)-pt(S,x),kp/2)
    for x in(252,843):spring(pt(S,x),km)
    return K,M,G,C,pt,xs,dict(H=H,A=A,R=R,S=S)
def modes(K,M,G):
    w,V=np.linalg.eig(np.linalg.solve(K.real,(M-G).real));ok=(w.real>0)&(abs(w.imag)<1e-6*abs(w));r=1/np.sqrt(w.real[ok]);o=np.argsort(r);return r[o]*30/pi,V[:,ok][:,o].real
def response(b,rpms,at):
    K,M,G,C,pt,xs,B=b;out=[]
    for n in rpms:
        w=n*pi/30;D=K+1j*w*C-w*w*(M-G);row=[]
        for body,x,m in at:
            U=m*2.5e-3/(45000*pi/30);u=np.linalg.solve(D,pt(body and B[body],x)*U*w*w)
            q=lambda body,x:abs(pt(body and B[body],x)@u)
            row.append((q('A',32)*w*1e3,q('A',236)*w*1e3,abs((pt(None,351)-pt(B['H'],351))@u)*4e7*1.2,abs((pt(B['H'],351)-pt(B['S'],351))@u)*7.55e8,abs(u[B['H']+1]-u[B['S']+1])*1.0e6,abs(u[:len(xs)*2:2]).max()*1e6))
        out.append(np.max(row,0))
    return np.array(out)
if __name__=='__main__':
    at=((None,435,22.),(None,803,22.),('R',134,5.55),('R',214,5.55));r=np.linspace(4500,47500,173)
    print('modes in rpm, then worst values for G2.5 unbalance: alternator case mm/s (peak), front bearing N, strut N, hub moment N m, rotor um')
    for ma in(22.,26.):
        for kp in(0,3e6,1e7,3e7,1e8,3e8):
            b=build(kp,ma=ma);f,V=modes(*b[:3]);z=response(b,r,at);run_=r>=41000
            i=np.argmax(z[:,:2].max(1))
            print('alternator %.0f kg plates %5.0f MN/m'%(ma,kp/1e6),'modes',(f[(f>3000)&(f<60000)]/1e3).round(1),'| run: case %.1f, brg %.0f, strut %.0f, M %.1f, rotor %.0f | all: case %.1f at %.0f, brg %.0f, M %.1f, rotor %.0f'%(z[run_][:,:2].max(),*z[run_].max(0)[2:],z[:,:2].max(),r[i],z[:,2].max(),z[:,4].max(),z[:,5].max()))
