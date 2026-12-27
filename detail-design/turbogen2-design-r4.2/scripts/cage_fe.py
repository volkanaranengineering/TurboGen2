"""Alternator bearing cage: 3D elastic FE of one spring bar with its fillets and a length of both end rings (flat, 1 of 16 bars).
Land end moves as a rigid ring, flange end is fixed. Lateral stiffness = N/2 x (radial + tangential stiffness of one bar)."""
import gmsh,numpy as np,sys
from skfem import *
from skfem.helpers import *
def bar(b,h,L,rf,N=16,R=31.8,ring=5.,E=200e3,nu=.29,size=.55):
    """b width, h radial thickness, L slot length between ring edges, rf corner radius, mm"""
    W=2*np.pi*R/N;gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);o=gmsh.model.occ
    v=o.addBox(0,-W/2,0,L+2*ring,W,h);cut=[]
    for s in(-1,1):
        g=(W-b)/2;y0=b/2 if s>0 else -b/2-g-3
        # window with rounded corners on the bar side; reaches past the sector edge
        r=o.addRectangle(ring,y0,-1,L,g+3,-1,rf);cut.append(o.extrude([(2,r)],0,0,h+2)[1])
    o.cut([(3,v)],cut);o.synchronize();gmsh.option.setNumber('Mesh.MeshSizeMax',size);gmsh.option.setNumber('Mesh.MeshSizeMin',.25)
    gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',10);gmsh.model.mesh.generate(3)
    ids,x,_=gmsh.model.mesh.getNodes();mp=np.full(ids.max()+1,-1);mp[ids]=np.arange(len(ids));T=mp[gmsh.model.mesh.getElementsByType(4)[1]].reshape(-1,4);X=x.reshape(-1,3);gmsh.finalize()
    u=np.unique(T);re=np.full(len(X),-1);re[u]=np.arange(len(u));m=MeshTet(X[u].T,re[T].T)
    B=Basis(m,ElementVector(ElementTetP2()),intorder=2);la=E*nu/((1+nu)*(1-2*nu));mu=E/2/(1+nu)
    @BilinearForm
    def K(u,v,w):
        e,f=sym_grad(u),sym_grad(v);return la*trace(e)*trace(f)+2*mu*ddot(e,f)
    A=K.assemble(B);TL=L+2*ring;D0=B.get_dofs(lambda x:x[0]<1e-6).all();D1=B.get_dofs(lambda x:x[0]>TL-1e-6)
    side=B.get_dofs(lambda x:np.isclose(abs(x[1]),W/2)).all(['u^2'])  # neighbours hold the ring sides
    out={}
    for nm,c in(('tangential','u^2'),('radial','u^3')):
        y=B.zeros();y[D1.all([c])]=1.;D=np.unique(np.r_[D0,D1.all()] if nm=='tangential' else np.r_[D0,D1.all(),side])
        s=solve(*condense(A,x=y,D=D));out[nm]=float(s@(A@s))
        U=B.interpolate(s);e=sym_grad(U);S=2*mu*e+la*trace(e)*np.eye(3)[:,:,None,None];dv=S-trace(S)/3*np.eye(3)[:,:,None,None];vm=np.sqrt(1.5*np.einsum('ij...,ij...',dv,dv))
        inn=B.global_coordinates().value[0];k=(inn>ring-.5)&(inn<TL-ring+.5);out[nm+'_vm_per_mm']=float(np.percentile(vm[k],99.9))
    out['K_N_mm']=N/2*(out['radial']+out['tangential']);out['elements']=m.t.shape[1];return out
if __name__=='__main__':
    for a in((1.9,1.6,12.5,1.),(2.2,1.6,13.,1.),(2.,1.5,13.,1.)):print(a,{k:round(v) for k,v in bar(*a).items()})
