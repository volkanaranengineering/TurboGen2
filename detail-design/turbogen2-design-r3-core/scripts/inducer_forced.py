"""Forced response of the impeller full blade to inlet velocity disturbances, from the 3D modes (see inducer3d.py). TG200.
Load: thin-aerofoil gust loading with a Sears-type reduction |S|, uniform phase over the blade. Mode stresses are summed. mm, tonne, s.
3D modal analysis of the impeller full blade (27-node bricks), clamped at the hub, with centrifugal prestress. TG200.
Blade shape is a simple radial-filament surface: 66 deg at the inlet tip, 18 deg backsweep. mm, tonne, s."""
import sys,numpy as np
from scipy.sparse.linalg import eigsh,spsolve
from skfem import *
from skfem.helpers import *
from scipy.spatial import cKDTree
import logging;logging.disable(50)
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
    f0=np.sqrt(v)/2/np.pi;o=np.argsort(f0);f0=f0[o];_=_[:,o];P=np.zeros((B.N,4));P[I]=_
    fb=FacetBasis(m,e,facets=[q for q in m.boundary_facets()if (m2.doflocs[2,m.facets[:,q]]>1-1e-9).all()],intorder=4)
    U0=m2.doflocs;e1=ElementHex2();b1=fb.with_element(e1)
    # interpolate the unit coordinates as geometry fields
    bb=Basis(m,ElementHex2());dl=cKDTree(m.doflocs.T).query(bb.doflocs.T)[1]
    uu=b1.interpolate(U0[0][dl]);ss=b1.interpolate(U0[1][dl])
    om=rpm*np.pi/30
    def sh(uu):return np.sqrt(np.clip(1-uu,0,1)/np.clip(uu,.004,1))
    R=lambda x:np.hypot(x[0],x[1])
    def lf(b,p):
        r=R(p.x);W=np.sqrt((om*r)**2+CX**2);sb=om*r/W
        return 2*RHOA*W*sb*sh(p.uu)*dot(p.n,b)     # per unit axial velocity (mm/s) and |S|=1; tonne mm s
    RHOA=1.15e-12;CX=170e3
    F=LinearForm(lf).assemble(fb,uu=uu)*CX
    mf=P.T@F                                          # mass-normalised modal force for 100% amplitude, |S|=1
    # aerodynamic damping: same operator on the blade's own normal velocity, C(k)=0.5
    D2=[]
    for j in range(4):
        w_=fb.interpolate(P[:,j]);D2.append(Functional(lambda p:.5*2*RHOA*np.hypot(om*R(p.x),CX)*sh(p.uu)*dot(p.n,p.w_)**2).assemble(fb,uu=uu,w_=w_))
    z=np.array(D2)/(2*2*np.pi*f0)
    st=[]
    for j in range(4):
        q=C(sym_grad(B.interpolate(P[:,j])));tr=trace(q)/3*np.eye(3).reshape(3,3,1,1);st.append(np.percentile(np.sqrt(1.5*ddot(q-tr,q-tr)),99.8))
    return f0,mf,z,np.array(st)

if __name__=='__main__':
    for rpm in(41400,43500,45000):
        f,mf,z,st=run(2.2,.7,rpm,20,7,le=.6);om=rpm*np.pi/30
        print(rpm,'per turn',(f/rpm*60).round(2),'aero damping %',(z*100).round(3))
        for n in(2,3,4,5,6,7):
            k=n*om*.040/330;S=1/np.sqrt(1+2*np.pi*k)
            row=[]
            for ze in(.001,.002,.004):
                w=n*om;w0=2*np.pi*f;a=abs(mf)*S*.01/np.sqrt((w0**2-w**2)**2+(2*ze*w0*w)**2)*st;row.append(float(a.sum().round(1)))
            pk=(abs(mf)*S*.01/(2*.002*(2*np.pi*f)**2)*st).round(1)
            print('  n',n,'S %.2f'%S,'MPa per 1% at total damping .1/.2/.4%:',row,'if resonant with mode 1, 2 at .2%:',pk[:2])
