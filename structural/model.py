"""Volume II. SI internally except layout inputs and output dimensions in mm."""
from pathlib import Path
from math import pi,sqrt,ceil
import os,csv,json,numpy as np
os.chdir(Path(__file__).resolve().parent)
def read(p):
 with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(name,r):
 with open(name+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,list(r[0]));w.writeheader();w.writerows(r)
def ring(d,i,l,rho):return pi/4*(d*d-i*i)*l*rho*1e-9
def disk(R,bore,h0,h1,rho,E,nu,alpha,w,delta,pull,extra,n,edge=None):
 # Axisymmetric plane stress with two Gauss points and radial DOF.
 x=np.linspace(bore,R,n+1);K=np.zeros((n+1,n+1));F=np.zeros(n+1)
 D=E/(1-nu**2)*np.array([[1,nu],[nu,1]])
 dx=x[1]-x[0];mass=J=0
 for i in range(n):
  sl=slice(i,i+2)
  for g in (-1/sqrt(3),1/sqrt(3)):
   N=np.array([1-g,1+g])/2;r=x[i]+dx*N[1];z=r/R
   B=np.array([[-1/dx,1/dx],N/r])
   dv=pi*r*dx*(h0+(h1-h0)*z*z);dm=rho*dv
   mass+=dm;J+=dm*r*r
   K[sl,sl]+=B.T@D@B*dv
   F[sl]+=N*dm*(1+extra)*w*w*r+B.T@D@np.ones(2)*(alpha*delta*z*z*dv)
 F[-1]+=pull
 if bore==0:K[0,:]=0;K[:,0]=0;K[0,0]=1;F[0]=0
 u=np.linalg.solve(K,F);rc=(x[1:]+x[:-1])/2
 if edge is not None and bore>0:
  edge.append(E*(u[0]/bore-alpha*delta*(bore/R)**2)/1e6)
 eps=np.array([np.diff(u)/dx,(u[1:]+u[:-1])/(2*rc)])
 sr,st=D@(eps-alpha*delta*(rc/R)**2)/1e6
 vm=np.sqrt(sr*sr-sr*st+st*st)
 return mass*(1+extra),J*(1+extra),u[-1]*1000,rc/R,sr,st,vm
def beam(span,segments,lumps,spring,mesh=32):
 # Flexible rotor spans only, two transverse DOFs per station in one plane.
 xs=np.unique(np.r_[np.linspace(0,span,mesh+1),[v[0] for v in lumps],[v[0] for v in segments]])
 xs=xs[(xs>=0)&(xs<=span)]
 K=np.zeros((len(xs)*2,)*2);M=K.copy()
 for i,L in enumerate(np.diff(xs)*.001):
  _,d,h=next(v for v in reversed(segments) if v[0]<=xs[i])
  sl=slice(2*i,2*i+4);EI=200e9*pi*(d**4-h**4)*1e-12/64
  K[sl,sl]+=EI/L**3*np.array([[12,6*L,-12,6*L],[6*L,4*L**2,-6*L,2*L**2],[-12,-6*L,12,-6*L],[6*L,2*L**2,-6*L,4*L**2]])
  M[sl,sl]+=ring(d,h,L*1000,7850)/420*np.array([[156,22*L,54,-13*L],[22*L,4*L**2,13*L,-3*L**2],[54,13*L,156,-22*L],[-13*L,-3*L**2,-22*L,4*L**2]])
 for a,m in lumps:M[2*np.argmin(abs(xs-a)),2*np.argmin(abs(xs-a))]+=m
 K[0,0]+=spring;K[-2,-2]+=spring
 A=np.linalg.inv(np.linalg.cholesky(M));return np.sqrt(np.linalg.eigvalsh(A@K@A.T)[:3])*30/pi
bom=[];profiles=[];checks=[];modes=[];out=[];stations=[];blade=[];meshes=[]
for k in (200,400):
 s=sqrt(k/200);p=Path(f'../refined/TG{k}')
 D=json.loads(Path(f'../final/TG{k}/design.json').read_text())['D']
 rpm=D['N_rpm'];w=rpm*pi/30;ti=4430;ni=8220;steel=7850
 maps=read(p/'compressor.csv')[0];dc=float(maps['D_mm']);assert abs(float(maps['hub_mm'])-44*s)<1e-5
 old=[r for r in read('../mechanical/components.csv') if int(r['kW'])==k and r['revision']=='final' and r['layout']=='B']
 pts=read(p/'envelope.csv');assert len(pts)==105
 maxT=max(float(r['Pt_kW'])*30000/pi/float(r['rpm']) for r in pts);pk=max(float(x['rpm']) for x in pts)
 assert len(list(p.glob('*ms/trajectory.csv')))==6
 for f in p.glob('*ms/trajectory.csv'):
  tr=read(f);maxT=max(maxT,max(float(r['turbine_W'])*30/pi/float(r['rpm']) for r in tr));pk=max(pk,max(float(x['rpm']) for x in tr))
 torque=1.5*maxT
 dp=max((float(x['PRc'])-1)*np.interp(float(x['ft']),np.arange(5)*5000,[14.696,12.228,10.108,8.297,6.759])*6894.757 for x in pts)*1.5
 shaft=38*s;pmshaft=32 if k==200 else 45
 def add(group,name,mat,x,d,i,l,m,method):
  assert m>0 and d>=i>=0
  bom.append(dict(kW=k,group=group,part=name,material=mat,x_mm=x*s,outer_mm=d,inner_mm=i,length_mm=l,kg=m,basis=method))
  return m
 # Reuse purchased package estimates with updated axial centers.
 loc={'Rotor yoke':134,'Magnet segments':134,'Retaining sleeve':134,'Stator steel':134,'Cu winding':134,'Jacket and covers':134,'PMA bearings':134,'Active rectifier':290,'Lube and pumps':290,'Local cooling':645,'ECU and harness':745,'Mounts and ties':555,'Injectors and rail':520}
 pm=0
 for item in old:
  name=item['component']
  if name not in loc:continue
  m=add(item['group'],name,item['material'],loc[name],*[float(item[q]) for q in ['OD_or_width_mm','ID_or_height_mm','axial_each_mm','total_kg']],item['method'])
  if name in ['Rotor yoke','Magnet segments','Retaining sleeve']:pm+=m
 def part(group,name,material,x,d,i,l,rho,fill=1):
  return add(group,name,material,x,d*s,i*s,l*s,ring(d*s,i*s,l*s,rho)*fill,f'{rho} kg/m3 x {fill:.4g} equivalent fill')
 part('PMA','PMA shaft','4340',145,pmshaft/s,.45*pmshaft/s,290,steel)
 part('Drive','Flex coupling','4340',296,84,38,50,steel,.52)
 part('Drive','Core bearings pair','Hybrid',606.5,76,38,22,steel,1.08)
 part('Drive','Bearing carriers pair','Steel',606.5,106,76,36,steel,1.5)
 part('Drive','Four seals','Steel',606.5,65,38,14,steel,2.2)
 part('Cold','Inlet','Al',349,324,319.6,118,2700,1.55)
 part('Cold','Diffuser','Ti64',445,1.60*dc/s,dc/s,32,ti,.40)
 part('Cold','Splitter case','Ti64',420,1.68*dc/s,1.6*dc/s,96,ti,.75)
 part('Burner','Pressure shell','718',552.5,374,370.8,165,ni,1.45)
 part('Burner','Outer liner','718',550,332,330,115,ni,1.2)
 part('Burner','Inner liner','718',550,198,196,115,ni,1.2)
 part('Hot','Shroud and casing','718',734,262,255,190,ni,1.55)
 outlet=sqrt(D['exhaust_area_m2']*4e6/pi+(110*s)**2)
 part('Exhaust','Outer exhaust','718',992.5,outlet/s+2.5,outlet/s,205,ni,1.35)
 part('Exhaust','Inner exhaust','718',992.5,110,107.5,205,ni,1.35)
 part('Exhaust','Heat shield','Steel',685,404,402.7,430,steel,1.2)
 parts=[];Js=0;flow=read(p/'rows.csv')
 for i in range(4):
  x=[435,691,747,803][i];name=['C','R1','R2','R3'][i]
  if i==0:
   R=dc*.0005;rho=ti;E=105e9;nu=.34;alpha=9e-6;grad=80;h0=44;h1=10;extra=.13;mb=rc=jb=0
  else:
   v,r=flow[2*i-2:2*i]
   R=float(r['hub_mm'])*.0005;tip=float(r['tip_mm'])*.0005
   rho=ni;E=170e9;nu=.30;alpha=14e-6;grad=140;h0=24;h1=15;extra=0
   rr=np.linspace(R,tip,501);dr=rr[1]-rr[0];rr=rr[:-1]+dr/2
   # Linear taper, variable tip/root area. Preserve the prior integrated blade volume.
   mb=ring(tip*2000,R*2000,22*s,ni)*.115
   taper=.20 if i==3 else .35
   A=mb/(ni*(tip-R)*(1+taper)/2*31)
   dm=ni*31*A*(1-(1-taper)*(rr-R)/(tip-R))*dr
   rc=(dm@rr)/mb;jb=dm@(rr**2)
   blade.append(dict(kW=k,row=name,root_mm=R*2000,tip_mm=tip*2000,span_mm=(tip-R)*1000,kg=mb,Aroot_mm2=A*1e6,root_MPa=mb*rc*w*w/(31*A*1e6),overspeed_MPa=1.21*mb*rc*w*w/(31*A*1e6),tip_speed=tip*w,taper=taper,reference_MPa=ni*w*w*(tip-R)*(.675*R+(tip-R)*1.70/6)/1e6))
   add('Hot','Blade set '+name,'718',x,tip*2000,R*2000,22*s,mb,'31 blades, 11.5% swept fill')
   vd=float(v['tip_mm']);vh=float(v['hub_mm'])
   add('Hot','Vane set '+str(i),'718',x-28,vd,vh,20*s,ring(vd,vh,20*s,ni)*.14,'34 vanes, 14% swept fill')
  for label,n,bore,ratio,dt in [('spin',160,0,1,0),('warm',160,0,1,grad),('speed110',160,0,1.1,grad),('bored',160,.019*s,1,grad),('coarse',80,0,1,grad),('fine',320,0,1,grad)]:
   speed=w*ratio;edge=[]
   m,J,u,z,sr,st,vm=disk(R,bore,h0*s/1000,h1*s/1000,rho,E,nu,alpha,speed,dt,mb*rc*speed**2,extra,n,edge)
   checks.append(dict(kW=k,row=name,case=label,rpm=speed*30/pi,deltaK=dt,bore_mm=bore*2000,peak_MPa=max(max(vm),abs(edge[0]) if edge else 0),peak_r_R=bore/R if edge and abs(edge[0])>max(vm) else z[vm.argmax()],rim_mm=u,mass_kg=m,polar=J))
   if label=='warm':
    parts.append((x,m+mb,h0));Js+=J+jb
    add('Cold' if not i else 'Hot','Wheel '+name,'Ti64' if not i else '718',x,R*2000,0,h0*s,m,f'parabolic to {h1*s:.3f} mm, added fraction {extra}')
   if label in ['warm','spin','bored']:
    profiles.extend(dict(kW=k,row=name,case=label,r_R=t,radial_MPa=a,hoop_MPa=b,vm_MPa=c) for t,a,b,c in zip(z,sr,st,vm))
  for n in (40,80,160,320):
   *_,vm=disk(R,0,.01,.01,rho,E,nu,alpha,w,0,0,0,n)
   exact=(3+nu)*rho*w*w*R*R/8e6
   meshes.append(dict(kW=k,row=name,elements=n,exact_MPa=exact,numeric_MPa=max(vm),relative_pct=100*(max(vm)/exact-1)))

 # Web centers are solid. Stub limits prevent overlap with integral hubs.
 for x0,x1,d,h in [(302,413,38,20),(457,645,38,20),(645,679,38,20),(703,735,38,20),(759,791,38,20),(815,890,38,20)]:
  mass=part('Drive',f'Stub {x0}-{x1}','4340',(x0+x1)/2,d,h,x1-x0,steel)
  Js+=mass*(d*d+h*h)*s*s/8e6
 for typ,L,seg,lumps in [('Stepped',511,[(0,38,20),(106,60,38),(294,38,20)],[(x-351,m) for x,m,_ in parts]),('Straight',511,[(0,38,20)],[(x-351,m) for x,m,_ in parts]),('Alternator',204,[(0,pmshaft/s,.45*pmshaft/s)],[(102,pm)])]:
  for spr in (1e8,3e8,6e8):
   # Shaft mass at web stations removed from the concentrated masses.
   weighted=[(x*s,m-(ring(38*s,20*s,parts[j][2]*s,steel) if typ!='Alternator' else 0)) for j,(x,m) in enumerate(lumps)]
   for mesh in (24,48):
    f=beam(L*s,[(x*s,d*s,h*s) for x,d,h in seg],weighted,spr*s,mesh)
    modes.append(dict(kW=k,system=typ,mesh=mesh,stiffness=spr*s,rpm1=f[0],rpm2=f[1],rpm3=f[2],ratio=f[0]/rpm))
 group=[r for r in bom if r['kW']==k]
 sub=sum(r['kg'] for r in group);cg=sum(r['x_mm']*r['kg'] for r in group)/sub/s
 add('Systems','Fittings','Mixed',cg,404*s,0,1095*s,.07*sub,'7 percent distributed subtotal')
 total=sub*1.07
 # Stationary installation and torque reactions
 aft=total*9.81*6*(cg-260)/590;fore=total*9.81*6-aft
 lug=max(aft,fore)/2+torque/(.38*s)
 dmin=(16*torque*1000/(pi*55*(1-(20/38)**4)))**(1/3)
 tau=16*torque*1000/(pi*shaft**3*(1-(20/38)**4))
 axial=dp*pi/4*(dc**2-(44*s)**2)*1e-6
 load=sum(m for x,m,h in parts)*6*9.81
 back=sum((x-351)*m for x,m,h in parts)*6*9.81/511
 M=max(abs((load-back)*(x-351)-sum((x-a)*m*6*9.81 for a,m,h in parts if a<x)) for x,m,h in parts)
 bending=32*M/(pi*shaft**3*(1-(20/38)**4))
 eq=sqrt(bending**2+3*tau**2)
 # Magnet ring equilibrium, two radial layers
 sleeve=(ni*(.042*s*w)**2+7500*(.0375*s*w)**2*5/4)/1e6
 core=sum(r['kg'] for r in group if r['group'] not in ['PMA','Systems'])
 uncertainty=sum(r['kg']*(.25 if r['group']=='Systems' else .15) for r in group)*1.07
 out.append(dict(kW=k,rpm=rpm,peak_rpm=pk,torque=maxT,design_torque=torque,min_shaft=dmin,tau=tau,bending=bending,eq=eq,axial_N=axial,radial_fore=load-back,radial_aft=back,DN=pk*shaft,pressure_MPa=dp/1e6,barrel_MPa=dp*372.4/3.2e6,flange_N=dp*pi/4*(.3708*s)**2,sleeve_MPa=sleeve,core_kg=core,dry_kg=total,band_kg=uncertainty,cg_mm=cg*s,mount_fore_N=fore,mount_aft_N=aft,lug_N=lug,bolt_shear_MPa=lug/(pi/4*(10*s)**2),lug_bearing_MPa=lug/(10*6*s*s),Jcore=Js,exhaust_OD=outlet,length=1095*s,width=474*s,height=694*s))
 for x,n in [(0,'front'),(32,'PMA F'),(134,'PMA mid'),(236,'PMA A'),(268,'PMA end'),(296,'coupling'),(351,'core F'),(435,'impeller'),(470,'barrel start'),(635,'barrel end'),(663,'V1'),(691,'R1'),(719,'V2'),(747,'R2'),(775,'V3'),(803,'R3'),(862,'core A'),(890,'exhaust'),(1095,'outlet')]:
  stations.append(dict(kW=k,item=n,x_mm=x*s))
for name,v in [('mass',bom),('profiles',profiles),('wheels',checks),('modes',modes),('summary',out),('stations',stations),('blades',blade),('mesh',meshes)]:save(name,v)
if __name__=='__main__':
 for a in out:print(a)
