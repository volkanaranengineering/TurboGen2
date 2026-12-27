"""Axisymmetric elastic FE (6-node triangles) for spin, temperature and pressure loads. mm, N, MPa, tonne."""
import numpy as np,gmsh,skfem as fem
from skfem.helpers import *
from skfem import MeshTri2,ElementTriP2,ElementVector,Basis,FacetBasis,BilinearForm,LinearForm,asm,condense,solve
def mesh(poly,size,refine=()):
    """poly: list of (r,z,local size). Returns quadratic mesh."""
    gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);g=gmsh.model.geo
    p=[g.addPoint(r,z,0,h or size) for r,z,h in poly];l=[g.addLine(a,b) for a,b in zip(p,p[1:]+p[:1])]
    g.addPlaneSurface([g.addCurveLoop(l)]);g.synchronize()
    gmsh.option.setNumber('Mesh.MeshSizeMax',size);gmsh.model.mesh.generate(2)
    ids,x,_=gmsh.model.mesh.getNodes();x=x.reshape(-1,3)[:,:2];mp={i:n for n,i in enumerate(ids)}
    et,_,en=gmsh.model.mesh.getElements(2);T=np.array([mp[i] for i in en[0]]).reshape(-1,3);gmsh.finalize()
    used=np.unique(T);re=-np.ones(len(x),int);re[used]=range(len(used))
    from skfem import MeshTri
    return MeshTri(x[used].T,re[T].T)
def run(m,E,nu,rho,alpha,w,T,tr=[],pin=None):
    """rho kg/m3; T(r,z) rise; tr list of (facet selector, fr(x), fz(x)) in MPa. Returns basis,stress at quadrature."""
    e=ElementVector(ElementTriP2());B=Basis(m,e,intorder=4)
    lam=E*nu/((1+nu)*(1-2*nu));mu=E/(2*(1+nu));ro=rho*1e-12
    def eps(u,x):return u.grad[0,0],u.grad[1,1],u.value[0]/x[0],u.grad[0,1]+u.grad[1,0]
    @BilinearForm
    def K(u,v,q):
        a=eps(u,q.x);b=eps(v,q.x);tu=a[0]+a[1]+a[2];tv=b[0]+b[1]+b[2]
        return (lam*tu*tv+2*mu*(a[0]*b[0]+a[1]*b[1]+a[2]*b[2])+mu*a[3]*b[3])*q.x[0]
    @LinearForm
    def F(v,q):
        b=eps(v,q.x);return (ro*w*w*q.x[0]*v.value[0]+(3*lam+2*mu)*alpha*T(q.x)*(b[0]+b[1]+b[2]))*q.x[0]
    A=asm(K,B);f=asm(F,B)
    for sel,fr,fz in tr:
        fb=FacetBasis(m,e,facets=m.facets_satisfying(sel,boundaries_only=True),intorder=4)
        f+=asm(LinearForm(lambda v,q:(fr(q.x)*v.value[0]+fz(q.x)*v.value[1])*q.x[0]),fb)
    ax=B.get_dofs(lambda x:x[0]<1e-6).all('u^1') if m.p[0].min()<1e-6 else np.array([],int)
    zp=[B.nodal_dofs[1,np.argmin((m.p[0]-pin[0])**2+(m.p[1]-pin[1])**2)]]
    u=solve(*condense(A,f,D=np.unique(np.r_[ax,zp])))
    U=B.interpolate(u);x=B.global_coordinates().value;a=eps(U,x);t=a[0]+a[1]+a[2];th=(3*lam+2*mu)*alpha*T(x)
    s=[lam*t+2*mu*a[i]-th for i in range(3)]+[mu*a[3]]
    vm=np.sqrt(.5*((s[0]-s[1])**2+(s[1]-s[2])**2+(s[2]-s[0])**2)+3*s[3]**2)
    return dict(x=x,s=s,vm=vm,dx=B.dx,u=u,B=B,n=m.t.shape[1])
def avghoop(r,sel=None):
    k=np.ones_like(r['vm'],bool) if sel is None else sel(r['x'])
    return (r['s'][2]*r['dx']*k).sum()/(r['dx']*k).sum()
