"""Run after compiling sweep.c as described in README. Durations in s."""
from dynamics import *
import ctypes as ct
from functools import lru_cache
run=ct.CDLL(str(Path('__pycache__/sweep.dll' if os.name=='nt' else '__pycache__/sweep.so').resolve())).integrate
run.argtypes=[ct.c_int]*4+[ct.c_double]*3+[ct.c_int]+[ct.c_double]*3+[ct.c_void_p]*8
run.restype=None
@lru_cache(None)
def system(k,pm,rate,n):
 s=sqrt(k/200)
 K,M,G,S,idx,supp=assemble(k,'PMA' if pm else 'Straight',rate*1e6,48,stations=True)
 T=np.linalg.inv(np.linalg.cholesky(M))
 e,V=np.linalg.eigh(T@K@T.T);Q=T.T@V[:,:n]
 load=np.zeros(len(K));load[::2]=9.81
 sag=np.linalg.solve(K,M@load)
 H=np.eye(len(K))[idx]
 if pm:
  H=np.repeat(H,2,axis=0)
  H[:,idx[0]+1]=np.array([-1.,1.])*one(bom,k,part='Rotor yoke')['length_mm']/2000
 return e[:n],Q.T@G@Q,Q.T@S@Q,Q[idx].T,H@Q,Q[supp],abs(H@sag)*1e6
def simulate(k,pm,rate,damp,down,duration,n=8,dt=.001,scale=1.,trace=False):
 s=sqrt(k/200);W=45000/s*pi/30;U=scale*1e-6*s**4
 a,g,S,P,H,B,sag=system(k,pm,rate,n)
 D=damp*s*S
 assert n<=20 and len(P.T)<=4
 q=np.linalg.solve(np.diag(a)+W**2*(g-np.eye(n))+1j*W*D,P*(U*W**2)) if down else np.zeros(P.shape,complex)
 nt=round((duration+.5)/dt);y=np.empty((nt+1,len(H)+2))
 args=[np.ascontiguousarray(x) for x in [a,g,D,P,H,B,q,y]]
 run(n,P.shape[1],len(H),nt,dt,W,duration,int(down),U,rate*1e6*s,damp*s,*[r.ctypes.data for r in args])
 assert np.isfinite(y).all()
 t=np.arange(nt+1)*dt;f=(1+(1 if down else -1)*np.cos(np.minimum(t/duration,1)*pi))/2
 stations=['PM-F','PM-A'] if pm else ['C','R1','R2','R3']
 meta=dict(kW=k,module='PMA' if pm else 'Core',K_MNm=rate*s,C_Nsm=damp*s,ramp='stop' if down else 'start',seconds=duration,U_gmm=U*1e6,dt_ms=dt*1000,modes=n)
 records=[];hist=[]
 for i,name in enumerate(stations):
  if pm:
   gap=(one(bom,k,part='Stator steel')['inner_mm']-one(bom,k,part='Retaining sleeve')['outer_mm'])*500
   free=np.full_like(f,gap-280*s-sag[i])
  else:
   r=one(gaps,k,row=name)
   elastic=one(checks,k,row=name,case='spin')['rim_mm']
   if i:
    b=one(blade,k,row=name)
    elastic+=b['span_mm']*b['root_MPa']/170000
   # Hold adverse case thermal closure at all speeds, remove 110% spin term.
   free=1000*(r['adverse']+elastic*(1.21-f*f))-sag[i]
  orbit=y[:,i];remain=free-orbit
  j=remain.argmin();h=orbit.argmax()
  records.append(dict(**meta,station=name,sag_um=sag[i],peak_um=orbit[h],peak_rpm=f[h]*W*30/pi,min_um=remain[j],min_time=t[j],min_rpm=f[j]*W*30/pi,free_um=free[j],usage=max(orbit/free),front_N=y[:,-2].max(),aft_N=y[:,-1].max()))
  if trace:
   for m in np.unique(np.r_[np.arange(0,len(t),round(.05/dt)),h,j,nt]):
    hist.append(dict(**meta,station=name,t=t[m],rpm=f[m]*W*30/pi,orbit_um=orbit[m],free_um=free[m],remaining_um=remain[m],front_N=y[m,-2],aft_N=y[m,-1]))
 return records,hist
def pairrun(k,pm,r,c,n=8,dt=.001,scale=1.,times=(12,24),trace=False):
 x,y=[simulate(k,pm,r,c,d,T,n,dt,scale,trace) for d,T in enumerate(times)]
 return x[0]+y[0],x[1]+y[1]
def study():
 grid=[];final=[];history=[];test=[];choices=[]
 for k in [200,400]:
  s=sqrt(k/200)
  for pm in [False,True]:
   typ='PMA' if pm else 'Core';N=45000/s
   for r in [30,40,50,60,80,100,125,150,200,300]:
    roots=np.array([sync(*assemble(k,'PMA' if pm else 'Straight',r*h*1e6,48)[:3]) for h in [.8,1,1.2]])
    m=1 if pm else 2
    sep=min(1-roots[:,m-1].max()/(.9*N),roots[:,m].min()/N-1)
    for c in [500,1000,2000,4000,6000,8000,10000]:
     runs,_=pairrun(k,pm,r,c)
     grid.append(dict(kW=k,module=typ,r=r,c=c,K_MNm=r*s,C_Nsm=c*s,lower_rpm=roots[1,m-1],upper_rpm=roots[1,m],sep_pct=100*sep,usage=max(x['usage'] for x in runs),min_um=min(x['min_um'] for x in runs),peak_um=max(x['peak_um'] for x in runs)))
   best=min([x for x in select(grid,k,module=typ) if x['sep_pct']>=15],key=lambda x:x['usage'])
   r,c=best['r'],best['c'];choices.append(best);print(best,flush=True)
   for label,rr,cc in [('prior',300,500),('selected',r,c)]:
    rows,trace=pairrun(k,pm,rr,cc,12,.00025,trace=True)
    final.extend(dict(config=label,**x) for x in rows);history.extend(dict(config=label,**x) for x in trace)
   for label,n,dt in [('grid',8,.001),('half',12,.0005),('fine',12,.000125),('modal',16,.00025)]:
    rows,_=pairrun(k,pm,r,c,n,dt)
    test.extend(dict(config=label,**x) for x in rows)
   for kr in [.8,1.,1.2]:
    for cr in [.7,1.3]:
     for times in [(6,12),(12,24),(24,48)]:
      rows,_=pairrun(k,pm,r*kr,c*cr,10,.0005,2,times)
      test.extend(dict(config='adverse',**x) for x in rows)
 for name,rows in [('bearing_grid',grid),('bearing_selection',choices),('transient_results',final),('sweep_history',history),('sensitivity',test)]:save(name,rows)

def check_dwell():
 checks=[]
 for k in [200,400]:
  s=sqrt(k/200)
  for pm in [False,True]:
   typ='PMA' if pm else 'Core'
   sel=one([dict(x,kW=int(x['kW'])) for x in read('bearing_selection.csv')],k,module=typ)
   r=float(sel['r']);c=float(sel['c'])
   K,M,G,S,idx,supp=assemble(k,'PMA' if pm else 'Straight',r*1e6,48,stations=True)
   for w in sync(K,M,G)[:1 if pm else 2]*pi/30:
    U=s**4*1e-6;n=12;dt=.00025
    a,g,R,P,H,B,_=system(k,pm,r,n)
    Z=K+w*w*(G-M)+1j*w*c*s*S
    full=np.linalg.solve(Z,np.eye(len(K))[:,idx]*(U*w*w))
    target=abs(full[idx[0]]).sum()*1e6
    y=np.empty((20001,len(H)+2));H=H.copy()
    H[0]=P[:,0]
    args=[np.ascontiguousarray(x) for x in [a,g,c*s*R,P,H,B,np.zeros(P.shape,complex),y]]
    run(n,len(idx),len(H),20000,dt,w,1e-9,0,U,r*1e6*s,c*s,*[x.ctypes.data for x in args])
    checks.append(dict(kW=k,module=typ,rpm=w*30/pi,harmonic_um=target,held_um=y[-1,0],difference_pct=100*(y[-1,0]/target-1)))
 save('dwell_check',checks)
if __name__=='__main__':study();check_dwell()
