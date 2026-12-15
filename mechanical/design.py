"""Paired dry-mass build, geometry and first-order mechanical screens. Lengths in mm."""
import csv,json,math,os
from pathlib import Path
from math import pi,sqrt,ceil
import numpy as np
os.chdir(Path(__file__).resolve().parent)
def read(f):
 with open(f,encoding='utf-8-sig') as file:return list(csv.DictReader(file))
def write(f,rows):
 with open(f,'w',newline='') as file:
  w=csv.DictWriter(file,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def ring(d,i,l,rho):
 assert d>i>=0 and l>0
 return pi/4*(d*d-i*i)*l*rho*1e-9
def shell(d,t,l,rho):return ring(d,d-2*t,l,rho)
def dia(a):return sqrt(4*a/pi)*1000
ti,ni,steel,al,cu,mag=4470,8220,7850,2700,8960,7500
dyn=read('../dynamic_comparison.csv')
bom=[];sizes=[];stage_rows=[];detail={};modes=[]
def beam(k,rev,arch,part,span,od,di,lumps,n):
 # Four DOF Euler-Bernoulli element. Ideal pinned ends, point masses, no gyros.
 xs=np.unique(np.r_[np.linspace(0,span,25),[x for x,m in lumps]])
 K=np.zeros((2*len(xs),)*2);M=K.copy()
 for j,L in enumerate(np.diff(xs)*.001):
  sl=slice(j*2,j*2+4);EI=200e9*pi*(od**4-di**4)*1e-12/64
  K[sl,sl]+=EI/L**3*np.array([[12,6*L,-12,6*L],[6*L,4*L*L,-6*L,2*L*L],[-12,-6*L,12,-6*L],[6*L,2*L*L,-6*L,4*L*L]])
  M[sl,sl]+=ring(od,di,L*1000,steel)/420*np.array([[156,22*L,54,-13*L],[22*L,4*L*L,13*L,-3*L*L],[54,13*L,156,-22*L],[-13*L,-3*L*L,-22*L,4*L*L]])
 for x,m in lumps:
  assert 0<x<span;M[2*np.argmin(abs(xs-x)),2*np.argmin(abs(xs-x))]+=m
 for spring in [0,1e8,3e8]:
  kk=K.copy();mm=M.copy()
  if spring:
   kk[0,0]+=spring;kk[-2,-2]+=spring
  else:
   free=np.delete(np.arange(len(K)),[0,len(K)-2]);kk=kk[np.ix_(free,free)];mm=mm[np.ix_(free,free)]
  B=np.linalg.inv(np.linalg.cholesky(mm));freq=np.sqrt(np.linalg.eigvalsh(B@kk@B.T)[:3])*30/pi
  modes.append(dict(kW=k,revision=rev,layout=arch,shaft=part,span_mm=span,support_N_m=spring or 'pinned',rpm1=freq[0],rpm2=freq[1],rpm3=freq[2],rated_rpm=n))
def design(k,rev,arch):
 path=Path('../'+rev+'/TG'+str(k));j=json.loads((path/'design.json').read_text());D=j['D'];e=j['EP'];g=D['geometry']
 cases=[{a:float(b) for a,b in row.items()} for row in read(path/'steady.csv')]
 hot=cases[-3];f=sqrt(k/200);n=D['N_rpm'];w=n*pi/30
 mx=lambda key:max(x[key] for x in cases)
 traces=[x for x in dyn if int(x['unit'])==k and x['revision']==('original' if rev=='baseline' else 'final')]
 tmax=max(float(x['peak_T4']) for x in traces)
 npk=max(mx('rpm'),n*max(float(x['rim_m_s']) for x in traces)/g['turbine_U_m_s'])
 wp=npk*pi/30
 # Peak shaft torque includes the full turbine work sent to the compressor.
 torque=max(x['Pt_kW']*30000/(pi*x['rpm']) for x in cases)
 ds=2*ceil((16*torque*1.5*1000/(pi*55*(1-.55**4)))**(1/3)/2)
 ds=max(ds,round(38*f));bore=ds*.55
 dc=g['compressor_D_m']*1000;dt=g['turbine_D_m']*1000
 eye=math.hypot(dia(max(x['air_kg_s']*287*x['inlet_K']/(1000*x['kPa']) for x in cases)/(.90*145)),1.30*ds)
 # PMA: equal torque density, 2-pole direct drive, air gap outside sleeve.
 dr=88*f;gap=1*f;L=ceil(e['rated_Nm']/(2*pi*(dr*.0005)**2*30000)*1000)
 PM=L+116*f;cp=PM+145*f;cc=cp+.26*dc
 cd=dc*1.54;ci=.91*dc
 flow=hot['air_kg_s']+hot['fuel_kg_h']/3600
 v=flow*287*(hot['T3_K']+hot['T4_K'])/2/(D['P4']*6894.757)*.004
 cl=max(115*f,1e9*v/(.75*pi/4*(cd**2-ci**2)))
 tx=cc+cl+50*f;axial=arch=='B'
 tl=180*f if axial else .44*dt
 tail=tx+tl+55*f;end=tail+205*f
 exh=math.hypot(dia(D['exhaust_area_m2']),110*f)
 outer=max(1.68*dc,cd+50*f,1.27*dt if not axial else 0,exh+20*f)
 pma_od=dr*2.04;ds2=round(32*f)
 comp=[];lumps=[];stages=[]
 def add(group,item,mat,od,id_,length,m,recipe,qty=1):
  assert m>0 and od>=id_>=0 and length>0
  comp.append(dict(kW=k,revision=rev,layout=arch,group=group,component=item,material=mat,qty=qty,OD_or_width_mm=od,ID_or_height_mm=id_,axial_each_mm=length,total_kg=m,method=recipe))
  return m
 # PMA core mass excludes shaft. Rectangular envelopes use width and height.
 hub=dr-18*f
 pm=add('PMA','Rotor yoke','Steel',hub,ds2,L,ring(hub,ds2,L,steel),'annulus')
 pm+=add('PMA','Magnet segments','NdFeB',dr-8*f,hub,L,.90*ring(dr-8*f,hub,L,mag),'90% arc fill')
 pm+=add('PMA','Retaining sleeve','718',dr,dr-8*f,L,shell(dr,4*f,L,ni),'4s wall')
 si=dr+2*gap;so=dr*1.86
 add('PMA','Stator steel','Fe-Si',so,si,L,.56*ring(so,si,L,7650),'56% of stack annulus')
 add('PMA','Cu winding','Copper',so,si,L*1.32,.22*ring(so,si,L*1.32,cu),'22% fill incl. 32% end turn length')
 add('PMA','Jacket and covers','Al',pma_od,so,PM,.62*ring(pma_od,so,PM,al)+2*ring(so,ds2,6*f,al),'62% jacket + 2 end plates')
 add('PMA','PMA shaft','Steel',ds2,.45*ds2,PM+18*f,ring(ds2,.45*ds2,PM+18*f,steel),'hollow')
 add('PMA','PMA bearings','Hybrid',2*ds2,ds2,.52*ds2,2*.54*ring(2*ds2,ds2,.52*ds2,steel),'54% solid steel equivalent',2)
 add('Drive','Flexible coupling','Steel',ds*2.2,ds,46*f,.52*ring(ds*2.2,ds,46*f,steel),'52% fill')
 add('Drive','Core shaft','Steel',ds,bore,tail-PM-15*f,ring(ds,bore,tail-PM-15*f-54*f*axial,steel),'shaft net of integral B discs')
 add('Drive','Core bearings','Hybrid',2*ds,ds,.56*ds,2*.54*ring(2*ds,ds,.56*ds,steel),'54% steel equivalent',2)
 add('Drive','Bearing carriers','Steel',ds*2.78,ds*2,ds*.95,2*.75*ring(ds*2.78,ds*2,ds*.95,steel),'75% fill',2)
 add('Drive','Seal packs','Steel',1.7*ds,ds,14*f,4*.55*ring(1.7*ds,ds,14*f,steel),'55% fill',4)
 add('Cold','Inlet and struts','Al',1.5*dc,eye,125*f,1.55*shell(1.5*dc,2.2*f**.5,125*f,al),'2.2 sqrt(s) skin x1.55')
 mc=add('Cold','Impeller','Ti-6Al-4V',dc,ds,.34*dc,.41*ring(dc,ds,.34*dc,ti),'41% hub, web and blade fill')
 add('Cold','Diffuser pack','Ti-6Al-4V',1.60*dc,dc,.14*dc,.40*ring(1.60*dc,dc,.14*dc,ti),'40% fill')
 add('Cold','Compressor case','Ti-6Al-4V',1.68*dc,1.60*dc,.44*dc,.75*ring(1.68*dc,1.60*dc,.44*dc,ti),'75% fill incl. ribs')
 add('Burner','Pressure barrel','718',cd+40*f,cd+40*f-3.2*sqrt(f),cl+50*f,1.45*shell(cd+40*f,1.6*sqrt(f),cl+50*f,ni),'1.6 sqrt(s) wall x1.45')
 add('Burner','Twin liners','718',cd,ci,cl,1.2*(shell(cd,1*sqrt(f),cl,ni)+shell(ci,1*sqrt(f),cl,ni)),'two skins x1.20 incl. dome')
 add('Burner','Injectors and rail','Steel',cd+48*f,cd,45*f,3.1*f**1.5,'allowance')
 if axial:
  dm=dt/sqrt(3);largest=0;mt=0
  for i in range(3):
   frac=(i+1)/3;temp=hot['T4_K']+(hot['T5_K']-hot['T4_K'])*frac
   pressure=D['P4']*6894.757/D['PRt']**frac
   area=flow*287*temp/(pressure*205*.85)
   h=area*1e6/(pi*dm);root=dm-h;tip=dm+h;largest=max(tip,largest)
   assert root>ds*1.35
   width=18*f
   disk=add('Hot',f'Disc {i+1}','718',root,0,width,ring(root,0,width,ni),'solid disc incl. stub center')
   blades=add('Hot',f'Blades {i+1}','718',tip,root,22*f,.115*ring(tip,root,22*f,ni),'11.5% annular fill')
   add('Hot',f'Vanes {i+1}','718',tip,root,20*f,.14*ring(tip,root,20*f,ni),'14% annular fill')
   pull=blades*wp**2*(dm*.0005)/(pi*root*width)
   disc_stress=.4125*ni*(root*.0005*wp)**2/1e6
   blade_stress=.5*ni*wp**2*((tip*.0005)**2-(root*.0005)**2)/1e6
   stages.append((root,tip));mt+=disk+blades;lumps.append((tx+(i*60+40)*f,disk+blades-ring(ds,bore,width,steel)))
   stage_rows.append(dict(kW=k,revision=rev,stage=i+1,mean_mm=dm,height_mm=h,hub_mm=root,tip_mm=tip,web_kg=disk,blades_kg=blades,disc_MPa=disc_stress,traction_MPa=pull,center_MPa=disc_stress+pull,blade_MPa=blade_stress,tapered_MPa=blade_stress*(1-.65*(.5+h/(6*dm))),bored_MPa=2*disc_stress+.175*ni*(ds*.0005*wp)**2/1e6+2*pull/(1-(ds/root)**2),tip_speed=tip*.0005*wp))
  casing=largest+36*f
 else:
  mt=add('Hot','Radial wheel','718',dt,ds,.30*dt,.35*ring(dt,ds,.30*dt,ni),'35% hub, web and blade fill')
  add('Hot','Nozzle ring','718',1.22*dt,dt,.115*dt,.32*ring(1.22*dt,dt,.115*dt,ni),'32% fill')
  casing=1.27*dt;lumps.append((tx+.54*tl,mt))
 add('Hot','Hot case and shroud','718',casing,casing-7*sqrt(f),tl+32*f,1.55*shell(casing,3.5*sqrt(f),tl+32*f,ni),'3.5 sqrt(s) wall x1.55')
 add('Exhaust','Exhaust diffuser','718',exh,110*f,205*f,1.35*(shell(exh,1.25*sqrt(f),205*f,ni)+shell(110*f,1.25*sqrt(f),205*f,ni)),'two shells x1.35 incl. struts')
 add('Exhaust','Thermal shield','Steel',outer+20*f,outer,tail-cc,1.2*shell(outer+20*f,.65,tail-cc,steel),'0.65 wall x1.20')
 add('Systems','Active rectifier','Mixed',320*f,100*f,280*f,200/16*(k/200)**.85,'12.5 kg x power ratio^0.85')
 add('Systems','Lube and pumps','Mixed',180*f,140*f,235*f,6*f**1.35,'allowance')
 add('Systems','Local cooling','Mixed',205*f,140*f,235*f,(6+2*axial)*f**1.65,'allowance incl. axial manifolds')
 add('Systems','ECU and harness','Mixed',210*f,85*f,175*f,4*f,'allowance')
 add('Systems','Mounts and ties','Steel',outer+70*f,60*f,135*f,6*f**1.8,'allowance')
 subtotal=sum(x['total_kg'] for x in comp)
 add('Systems','Joints and fittings','Mixed',outer,0,end,.07*subtotal,'distributed 7% of subtotal')
 bom.extend(comp)
 by={gr:sum(x['total_kg'] for x in comp if x['group']==gr) for gr in ['Cold','Burner','Hot','Drive','Exhaust','PMA','Systems']}
 support=PM+75*f;span=tail-support
 beam(k,rev,arch,'core',span,ds,bore,[(cp-support,mc)]+[(x-support,m) for x,m in lumps],n)
 beam(k,rev,arch,'PMA',PM-44*f,ds2,.45*ds2,[((PM-44*f)/2,pm)],n)
 # Stationary outside dimensions include the top converter and bottom service pack.
 width=max(outer+70*f,385*f);height=outer+20*f+290*f
 r=dict(kW=k,revision=rev,layout=arch,dry_kg=sum(by.values()),**by,length=end,width=width,height=height,
  dc=dc,eye=eye,dt=dt,caseOD=casing,outer=outer,cd=cd,ci=ci,cl=cl,exh=exh,ds=ds,bore=bore,ds2=ds2,dr=dr,L=L,PM=PM,pma_od=pma_od,cp=cp,cc=cc,tx=tx,tl=tl,tail=tail,span=span,
  turbine_Nm=torque,shaft_shear_MPa=16*torque*1000/(pi*ds**3*(1-.55**4)),pm_Nm=mx('torque_Nm'),pma_A=mx('line_A'),peak_rpm=npk,DN=ds*npk,
  sleeve_MPa=(ni+mag*5/4)*(dr*.0005*wp)**2/1e6,
  hooptube_MPa=max((x['PR']-1)*x['kPa']*.001 for x in cases)*(cd+40*f)/(3.2*sqrt(f)),
  discTi_MPa=(3+.34)/8*ti*(dc*.0005*wp)**2/1e6,
  radial718_MPa=.4125*ni*(dt*.0005*wp)**2/1e6,
  hotK=tmax,cooling=(tmax-922)/(tmax-hot['T3_K']),rpm=n,frequency=n/60,
  pm_loss=k*(1/j['generator']['eta']-1)*j['generator']['ac_W']/D['electrical_W'],
  total_electrical_loss=mx('shaft_kW')-k)
 sizes.append(r);detail[k,rev,arch]=stages
for k in [200,400]:
 for rev in ['baseline','final']:
  for arch in 'AB':design(k,rev,arch)
write('components.csv',bom);write('mechanical_summary.csv',sizes);write('stages.csv',stage_rows);write('lateral_modes.csv',modes)
for r in sizes:print(r['kW'],r['revision'],r['layout'],round(r['dry_kg'],2),*[round(r[t],1) for t in ('Cold','Burner','Hot','Drive','Exhaust','PMA','Systems','length','width','height')])

def get(k,rev,arch):return next(r for r in sizes if (r['kW'],r['revision'],r['layout'])==(k,rev,arch))
audit=[]
for k in (200,400):
 for arch in 'AB':
  a,b=[get(k,v,arch) for v in ['baseline','final']]
  # Shared ±25% factors on each component. Unknown redesign mass added separately.
  pair=[[x for x in bom if (x['kW'],x['revision'],x['layout'])==(k,v,arch)] for v in ('baseline','final')]
  assert [x['component'] for x in pair[0]]==[x['component'] for x in pair[1]]
  dif=np.array([x['total_kg']-y['total_kg'] for x,y in zip(*pair)])
  delta=a['dry_kg']-b['dry_kg'];assert abs(sum(dif)-delta)<1e-7
  audit.append(dict(kW=k,layout=arch,baseline=a['dry_kg'],selected=b['dry_kg'],delta=delta,pct=delta/a['dry_kg']*100,shared_low=delta-.25*sum(abs(dif)),shared_high=delta+.25*sum(abs(dif)),after_1pct_extra=delta-.01*b['dry_kg']))
  for r,components in zip((a,b),pair):
   assert r['caseOD']<=r['outer'] and r['eye']<r['dc'] and r['exh']<r['outer']
   assert abs(sum(x['total_kg'] for x in components)-r['dry_kg'])<1e-8
   assert r['cp']<r['cc']<r['tx']<r['tail']<r['length']
write('mass_audit.csv',audit)


# Equivalent polar inertia. Treat thickness and solid fill as uniform over each annulus.
inertia=[]
for z in sizes:
 k=z['kW'];rev=z['revision'];a=z['layout']
 d=json.loads(Path(f'../{rev}/TG{k}/design.json').read_text())['D']
 for group,key,items in [('core','Jrotor_kgm2',['Core shaft','Flexible coupling','Impeller','Radial wheel','Disc ','Blades ']),('PMA','Jmachine_kgm2',['PMA shaft','Rotor yoke','Magnet segments','Retaining sleeve'])]:
  polar=0
  for q in bom:
   if (q['kW'],q['revision'],q['layout'])!=(k,rev,a) or not any(q['component'].startswith(n) for n in items):continue
   polar+=q['total_kg']*(q['OD_or_width_mm']**2+q['ID_or_height_mm']**2)/8e6
  inertia.append(dict(kW=k,revision=rev,layout=a,rotor=group,annulus_kgm2=polar,simulated_kgm2=d[key],ratio=polar/d[key]))
write('inertia.csv',inertia)
