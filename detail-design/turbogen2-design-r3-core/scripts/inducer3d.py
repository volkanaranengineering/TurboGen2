"""3D modal analysis of the impeller full blade (27-node bricks), clamped at the hub, with centrifugal prestress. TG200.
Blade shape is a simple radial-filament surface: 66 deg at the inlet tip, 18 deg backsweep. mm, tonne, s."""
import sys,numpy as np
from scipy.sparse.linalg import eigsh,spsolve
from skfem import *
from skfem.helpers import *
E,NU,RHO=112e3,.32,4.54e-9
def run(tr,tt,rpm,nm=26,ns=9,te=1.2,sweep=0.,le=1.):
    """tr,tt root and tip thickness in the inducer; both blend to te at the exit. sweep: tip leading edge cut back, mm. le: thickness factor at the leading edge"""
    w=rpm*np.pi/30;u=np.linspace(0,1,801);a=u*np.pi/2
    rs=67+40.93*(1-np.cos(a));zs=-48+45*np.sin(a);dm=np.r_[0,np.hypot(np.diff(rs),np.diff(zs))]
    sm=np.cumsum(dm)/dm.sum();beta=np.radians(66+(18-66)*sm);th=np.cumsum(np.tan(beta)/rs*dm)
    def X(p):
        U,S,T=p;c=sweep/dm.sum()*S**1.5;v=c+(1-c)*U;A=v*np.pi/2
        rh,zh=22+85.93*(1-np.cos(A)),-48+56*np.sin(A);rr=67+40.93*(1-np.cos(A));zz=-48+45*np.sin(A)
        r=rh+(rr-rh)*S;z=zh+(zz-zh)*S;q=np.interp(v,u,th);b=np.arctan(np.tan(np.interp(v,u,beta))*np.clip(r/rr,0,1))
        t=(tr+(tt-tr)*S)*(1-v)+te*(1.25-.5*S)*v;t=t*(le+(1-le)*np.clip(U/.08,0,1))
        q=q+(T-.5)*t/np.cos(b)/r
        return np.array([r*np.cos(q),r*np.sin(q),z])
    g=lambda n,k=1.:np.linspace(0,1,n+1)**k
    m0=MeshHex.init_tensor(g(nm,1.25),g(ns),g(1))
    m2=MeshHex2.from_mesh(m0);m=MeshHex2(X(m2.doflocs),m2.t) 
    e=ElementVector(ElementHex2());B=Basis(m,e,intorder=4)
    lam=E*NU/((1+NU)*(1-2*NU));mu=E/2/(1+NU)
    C=lambda x:lam*trace(x)*np.eye(3).reshape(3,3,1,1)+2*mu*x
    K=BilinearForm(lambda a,b,_:ddot(C(sym_grad(a)),sym_grad(b))).assemble(B)
    M=BilinearForm(lambda a,b,_:RHO*dot(a,b)).assemble(B)
    Ks=BilinearForm(lambda a,b,_:RHO*w*w*(a[0]*b[0]+a[1]*b[1])).assemble(B)     # spin softening
    f=LinearForm(lambda b,x:RHO*w*w*(x.x[0]*b[0]+x.x[1]*b[1])).assemble(B)
    ref=m2.doflocs;clamp=np.nonzero(ref[1]<1e-9)[0]
    # dof lookup by position on the mapped mesh
    loc=B.doflocs;import scipy.spatial as sp
    tree=sp.cKDTree(m.doflocs[:,clamp].T);d,_=tree.query(loc.T);D=np.nonzero(d<1e-6)[0];I=np.setdiff1d(np.arange(B.N),D)
    x=np.zeros(B.N)
    if w:x[I]=spsolve((K-Ks)[I][:,I].tocsc(),f[I])
    s=C(sym_grad(B.interpolate(x)))
    G=BilinearForm(lambda a,b,p:sum(p.s[i][j]*sum(grad(a)[k][i]*grad(b)[k][j] for k in range(3)) for i in range(3) for j in range(3))).assemble(B,s=s) if w else 0*K
    A=(K+G-Ks)[I][:,I].tocsc();v,_=eigsh(A,4,M[I][:,I].tocsc(),sigma=0)
    vm=np.sqrt(1.5*ddot(s-trace(s)*np.eye(3).reshape(3,3,1,1)/3,s-trace(s)*np.eye(3).reshape(3,3,1,1)/3))
    return np.sort(np.sqrt(v)/2/np.pi),float(np.percentile(vm,98)),float(M.sum()/3*1e6)
if __name__=='__main__':
    for nm,ns in((16,6),(26,9)):print('mesh',nm,ns,run(1.8,.8,45000,nm,ns))
    print('flat check done');
    for a in((1.8,.8),(2.2,.7),(2.6,.7)):
        for sw in(0,6):
            o=[run(*a,r,20,7,sweep=sw,le=.6) for r in(41400,45000)];print(a,'sweep',sw,'per turn',(o[0][0]/690).round(2),(o[1][0]/750).round(2),'stress %.0f MPa, blade %.1f g'%o[1][1:])
