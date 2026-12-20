"""Revision C. Isotropic rotor, SI, complex circular coordinates."""
from review import *
def assemble(k,kind,rate,n,overhang=1,stations=False):
 s=sqrt(k/200); pm=kind=='PMA'
 d,h=(32 if k==200 else 45,14.4 if k==200 else 20.25) if pm else (38*s,20*s)
 a,b,supports=(0,290,[32,236]) if pm else (302,890,[351,862])
 items=[]
 if pm:
  rings=[one(bom,k,part=p) for p in ('Rotor yoke','Magnet segments','Retaining sleeve')]
  m=sum(r['kg'] for r in rings)
  J=sum(r['kg']*(r['outer_mm']**2+r['inner_mm']**2)/8e6 for r in rings)
  items.append((134,m,J,J/2+m*(rings[0]['length_mm']*.001)**2/12))
 else:
  for x,t in zip([435,691,747,803],['C','R1','R2','R3']):
   w=one(checks,k,row=t,case='warm');m=w['mass_kg'];J=w['polar']
   L=(44 if t=='C' else 24)*s
   displaced=ring(d,h,L,7850)
   m-=displaced;J-=displaced*(d*d+h*h)/8e6
   if t!='C':
    row=one(blade,k,row=t);u=np.linspace(.0005,.9995,1000)
    radii=(row['root_mm']/2+u*row['span_mm'])*.001
    J+=row['kg']*np.average(radii**2,weights=1-(1-row['taper'])*u)
    m+=row['kg']
   items.append((x,m,J,J/2+m*(L*.001)**2/12))
 m=.5*one(bom,k,part='Flex coupling')['kg']*overhang
 J=m*(84**2+38**2)*s*s/8e6
 items.append((b if pm else a,m,J,J/2+m*(.025*s)**2/12))
 ends=sorted(set([a,b,*supports,*[v[0] for v in items]]+([457,645] if kind=='Stepped' else [])))
 xs=np.concatenate([np.linspace(i,j,ceil((j-i)*n/(b-a)),endpoint=False) for i,j in zip(ends,ends[1:])]+[[b]])
 ix=lambda x:2*np.argmin(abs(xs-x))
 K,M,G,S=np.zeros((4,2*len(xs),2*len(xs)))
 for i,L in enumerate(np.diff(xs)*s*.001):
  D,H=(60*s,38*s) if kind=='Stepped' and 457<=xs[i]<645 else (d,h)
  A=pi*(D**2-H**2)/4e6;I=pi*(D**4-H**4)/64e12
  E=200e9;phi=12*E*I/(.8*(E/2.6)*A*L**2)
  sl=slice(2*i,2*i+4)
  K[sl,sl]+=E*I/(1+phi)/L**3*np.array([[12,6*L,-12,6*L],[6*L,(4+phi)*L**2,-6*L,(2-phi)*L**2],[-12,-6*L,12,-6*L],[6*L,(2-phi)*L**2,-6*L,(4+phi)*L**2]])
  # Linear consistent inertia, shear-flexible static element.
  for j in [0,1]:
   ind=[2*i+j,2*i+2+j];idx=np.ix_(ind,ind)
   mass=7850*(I if j else A)*L/6*np.array([[2,1],[1,2]])
   M[idx]+=mass
   if j:G[idx]+=2*mass
 for x,m,jp,jd in items:
  i=ix(x);M[i,i]+=m;M[i+1,i+1]+=jd;G[i+1,i+1]+=jp
 for x in supports:S[ix(x),ix(x)]=1
 K+=rate*s*S
 if stations:return K,M,G,S,[ix(x) for x,*_ in items[:-1]],[ix(x) for x in supports]
 return K,M,G,S,ix(items[0][0]),ix(items[-2][0])
def sync(K,M,G):
 # Eigenvalues of inv(L) (M-G) inv(L.T) equal reciprocal squared 1x speeds.
 B=np.linalg.inv(np.linalg.cholesky(K))
 u=np.linalg.eigvalsh(B@(M-G)@B.T)[::-1]
 return 30/pi/np.sqrt(u[u>0][:3])
def modal(K,M,G,S,p,t,count=16):
 B=np.linalg.inv(np.linalg.cholesky(M))
 e,V=np.linalg.eigh(B@K@B.T);Q=B.T@V[:,:count]
 return np.diag(e[:count]),Q.T@G@Q,Q.T@S@Q,Q[p],Q[t]
def whirl(A,g,spin):
 # λ²I - Ωλg - A = 0. Positive roots co-rotate.
 z=np.diag(np.sqrt(A.diagonal()))
 roots=np.linalg.eigvalsh(np.block([[spin*g,z],[z,0*z]]))
 return np.r_[roots[roots>0][:3],-roots[roots<0][-3:][::-1]]
cross=[];camp=[];response=[];verification=[]
for a in out:
 k=a['kW'];s=sqrt(k/200);N=a['rpm']
 for kind in ['Straight','Stepped','PMA']:
  for rate in [1e8,3e8,6e8]:
   data=assemble(k,kind,rate,48)
   speeds=sync(*data[:3])
   coarse=sync(*assemble(k,kind,rate,24)[:3])
   bare=sync(*assemble(k,kind,rate,48,0)[:3])
   A,g,S,p,t=modal(*data)
   reduced=sync(A,np.eye(len(A)),g)
   cross.append(dict(kW=k,shaft=kind,MNm=rate*s/1e6,base=rate/1e6,N=N,f1=speeds[0],f2=speeds[1],f3=speeds[2],bare1=bare[0],bare2=bare[1],mesh_pct=100*max(abs(coarse[:2]/speeds[:2]-1)),modal_pct=100*max(abs(reduced[:2]/speeds[:2]-1))))
   if rate==3e8:
    for speed in np.linspace(0,1.2*N,61):
     freqs=whirl(A,g,speed*pi/30)*30/pi
     camp.append(dict(kW=k,shaft=kind,rpm=speed,**dict(zip(['F1','F2','F3','B1','B2','B3'],freqs))))
   for c in [500,2000]:
    for speed in np.r_[np.linspace(.9*N,N,101),speeds[:2]]:
     w=speed*pi/30
     u=np.linalg.solve(A+w*w*(g-np.eye(len(A)))+1j*w*c*s*S,p*1e-6*w*w)
     source=abs(p@u)*1e6;aft=abs(t@u)*1e6;delta=0
     if speed in speeds[:2] or abs(speed-N)<1e-6:
      K,M,G,B,idx,tail=data
      f=np.zeros(len(K));f[idx]=1e-6*w*w
      full=np.linalg.solve(K+w*w*(G-M)+1j*w*c*s*B,f)
      delta=abs(source/(abs(full[idx])*1e6)-1)*100
      source=abs(full[idx])*1e6;aft=abs(full[tail])*1e6
     response.append(dict(kW=k,shaft=kind,base=rate/1e6,c_Nsm=c*s,case="band" if .9*N<=speed<=N else "F1" if speed==speeds[0] else "F2",rpm=speed,source_um=source,aft_um=aft,check_pct=delta if speed in speeds[:2] or abs(speed-N)<1e-6 else ""))
for k in [200,400]:
 for name in ['C','R1']:
  R=one(bom,k,part='Wheel '+name)['outer_mm']/2000
  a=.019*sqrt(k/200);w=one(out,k)['rpm']*pi/30
  rho,E,v,al=(4430,105e9,.34,9e-6) if name=='C' else (8220,170e9,.30,14e-6)
  for n in [80,160,320]:
   edge=[]
   _,_,_,z,sr,st,vm=disk(R,a,.01,.01,rho,E,v,al,w,0,0,0,n,edge)
   exact=rho*w*w*((3+v)*R**2+(1-v)*a**2)/4e6
   _,_,u,zz,r,h,_=disk(R,0,.01,.01,rho,E,v,al,0,100,0,0,n)
   T=E*al*100/4e6
   verification.append(dict(kW=k,row=name,n=n,bore_exact=exact,edge_MPa=edge[0],edge_error_pct=100*(edge[0]/exact-1),first_hoop=st[0],error_pct=100*(st[0]/exact-1),thermal_error_MPa=max(abs(h-T*(1-3*zz**2))),rim_error_mm=u-1000*R*al*50))
for name,rows in [('crossings',cross),('campbell',camp),('response',response),('verification',verification)]:save(name,rows)
if __name__=='__main__':
 for r in cross[:9]:print(*(round(float(r[t]),4) for t in ['base','f1','f2','f3','bare1','bare2','mesh_pct','modal_pct']))


torsion=[]
for a,j in zip(out,audit):
 k=a['kW'];s=sqrt(k/200);N=a['rpm']
 # Rigid modules and equivalent inter-module stiffness. Half coupling inertia per module.
 half=one(bom,k,part='Flex coupling')['kg']*(84**2+38**2)*s*s/16e6
 mu=1/(1/(a['Jcore']+half)+1/(j['PMA_J']+half))
 for spring in [5e3,20e3,80e3]:
  torsion.append(dict(kW=k,Jred=mu,K_Nm_rad=spring*s**3,Hz=sqrt(spring*s**3/mu)/(2*pi),Klow=mu*(.9*N*pi/30)**2,Khigh=mu*(N*pi/30)**2))
save('torsion',torsion)
assert max(abs(r['edge_error_pct']) for r in verification if r['n']==160)<.01
assert max(r['mesh_pct'] for r in cross)<.1
assert max(r['modal_pct'] for r in cross)<.001
assert max(r['check_pct'] or 0 for r in response)<.5
for r in camp:
 if r['rpm']==0:assert max(abs(r['F'+i]-r['B'+i]) for i in '123')<1e-4
# Single tilt degree of freedom with known forward/backward split.
K=np.array([[25.]])
for u in [0.,2.,8.]:
 roots=whirl(K,np.array([[1.5]]),u)
 assert np.allclose(roots,np.array([1,-1])*.75*u+sqrt(25+(.75*u)**2))
