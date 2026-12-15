"""Fixed-geometry, six-row axial turbine matching. SI units, radians internally."""
from pathlib import Path
from math import *
import csv,json,os
os.chdir(Path(__file__).resolve().parent)
def read(p):
 with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(p,rows):
 with open(p,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
R=287.;cp=1155.;g=cp/(cp-R);b=cp/R
# Row fractions of compressor airflow. Vane, rotor, repeated in flow order.
splits=[.013,.015,.008,.010,.004,.005]
bleed=sum(splits)
def flux(m):return sqrt(g/R)*m*(1+(g-1)*m*m/2)**(-.5*(g+1)/(g-1))
def velocity(M,T):return M*sqrt(g*R*T/(1+(g-1)*M*M/2))
def rowloss(M,Y):
 # Total pressure drop as a multiple of exit dynamic pressure, Pt_in/Pt_out = 1 + Y*q/Pt_out
 return 1+Y*.5*g*M*M/(1+.5*(g-1)*M*M)**b
def solveM(target,Y):
 lo=0;hi=1
 # find first root of mass flux including pressure loss (maximum just below sonic)
 for _ in range(31):
  m=(lo+hi)/2
  if flux(m)/rowloss(m,Y)<target:lo=m
  else:hi=m
 if abs(flux(hi)/rowloss(hi,Y)-target)>1e-7:raise ValueError('capacity')
 return hi
class Turbine:
 def __init__(self,k):
  base=Path('../final/TG'+str(k));self.k=k;self.out=Path('TG'+str(k));self.out.mkdir(exist_ok=True)
  d=json.loads((base/'design.json').read_text())['D']
  self.n=d['N_rpm'];self.dm=d['geometry']['turbine_D_m']/sqrt(3)
  self.u=pi*self.dm*self.n/60;self.p=d['P4']*6894.757;self.pr=d['PRt']
  self.air=d['Wair_lbm_s']*.45359237;self.fuel=d['fuel_lbm_s']*.45359237
  self.w=self.air+self.fuel;self.tc=d['T3_R']/1.8
  self.power=d['turbine_W'];self.cool=[x*self.air/self.w for x in splits]
  self.s=sqrt(k/200)
  self.T=1295.
  for _ in range(6):
   lo,hi=.55,1.1
   for __ in range(40):
    psi=.5*(lo+hi)
    res=self.march(self.w,1,psi)
    if res['PR']<self.pr:lo=psi
    else:hi=psi
   self.T*=self.power/res['power_W']
  self.psi=psi
  self.design=self.march(self.w,1,psi,record=True)
  self.geometry=self.last
  self.nc=self.n/sqrt(self.T/288.15);self.factor=sqrt(self.T/288.15)/(self.p/101325)
 def march(self,flow,speed,psi=None,record=False):
  # Stagnation states in the stationary frame except tr and pr (row-relative).
  U=self.u*speed;P=self.p;T=self.T;cw=0;cx=205.;w=flow*(1-sum(self.cool));power=0;highest=0;maxinc=0
  if record:self.last=[]
  for i,split in enumerate(self.cool):
   rotor=i%2;u=U*rotor;wc=flow*split
   tin=T;pin=P;w0=w;w+=wc
   T=(T*w0+wc*self.tc)/w;P*=1-.30*wc/w;cw*=w0/w
   tr=T+(u*u-2*u*cw)/(2*cp);pr=P*(tr/T)**b
   angle=atan2(cw-u,cx);ctin=cw
   # Empirical study losses, not OEM correlations. Secondary loss depends on span.
   chord=(.022 if rotor else .020)*self.s
   if psi is not None:
    cx=205.
    cw=(cw-psi*U) if rotor else (.5+.5*psi)*U
    out=atan2(cw-u,cx);vel=hypot(cx,cw-u)
    ts=tr-vel*vel/(2*cp);M=vel/sqrt(g*R*ts)
    Y=.115
    for repeat in range(7):
     ps=pr/rowloss(M,Y)*(ts/tr)**b
     area=w*R*ts/(ps*cx*.94);h=area/(pi*self.dm)
     Y=(.089 if rotor else .068)+.035*chord/h+(.55*.00035*self.s/h if rotor else 0)
    inc=0;Y0=Y
   else:
    geom=self.geometry[i];out=radians(geom['exit_deg']);area=geom['area_m2'];h=geom['span_mm']/1000
    inc=angle-radians(geom['entry_deg']);Y0=geom['Y0'];Y=Y0+.85*sin(inc)**2
    M=solveM(w*sqrt(tr)/(pr*.94*area*cos(out)),Y)
    vel=velocity(M,tr);cx=vel*cos(out);cw=u+vel*sin(out)
    ts=tr-vel*vel/(2*cp);ps=pr/rowloss(M,Y)*(ts/tr)**b
   highest=max(highest,M);maxinc=max(maxinc,abs(degrees(inc)))
   work=u*(ctin-cw);power+=w*work;T-=work/cp
   P=ps*(T/ts)**b
   if record:
    count=round(pi*self.dm*1.25/chord)
    self.last.append(dict(row=['V1','R1','V2','R2','V3','R3'][i],flow=w,coolant=wc,Tin_K=tin,Tout_K=T,Pin_kPa=pin/1000,Pout_kPa=P/1000,
      static_K=ts,static_kPa=ps/1000,entry_deg=degrees(angle),exit_deg=degrees(out),alpha_deg=degrees(atan2(cw,cx)),beta_deg=degrees(atan2(cw-U,cx)),Cax=cx,Ctheta_in=ctin,Ctheta_out=cw,Mach=M,Y0=Y0,Y=Y,incidence=degrees(inc),
      work_kJ_kg=work/1e3,power_kW=w*work/1000,area_m2=area,span_mm=h*1000,hub_mm=(self.dm-h)*1000,tip_mm=(self.dm+h)*1000,axial_chord_mm=chord*1000,count=count,pitch_mm=pi*self.dm*1000/count))
  tm=self.T*(1-sum(self.cool))+self.tc*sum(self.cool)
  assert abs(flow*cp*(tm-T)-power)<1e-5
  ratio=self.p/P
  return dict(PR=ratio,eta=power/(flow*cp*tm*(1-ratio**(-1/b))),power_W=power,maxM=highest,inc_deg=maxinc,Tout_K=T)
 def operating(self,pr,n,record=False):
  lo=.42*self.w;hi=1.4*self.w
  for _ in range(36):
   w=(lo+hi)/2
   try:value=self.march(w,n)['PR']
   except ValueError:value=1e6
   if value<pr:lo=w
   else:hi=w
  result=self.march(lo,n,record=record)
  if abs(result['PR']-pr)>1e-4:raise ValueError(('unmatched',pr,n,result))
  return dict(speed=n,ratio=pr,Ncorr_rpm=n*self.nc,Wcorr_kg_s=lo*self.factor,**result)
 def generate(self):
  save(self.out/'rows.csv',self.geometry)
  rows=[]
  for i in range(13):
   for j in range(24):
    rows.append(self.operating(2.875+.125*j,.85+i*.025))
  save(self.out/'map.csv',rows)
  save(self.out/'reference.csv',[dict(Dm_mm=self.dm*1000,T4_K=self.T,N_rpm=self.n,P4_kPa=self.p/1000,U=self.u,psi=self.psi,phi=205/self.u,bleed=bleed,nc=self.nc,Wc=self.factor*self.w,**self.design)])
if __name__=='__main__':
 for k in [200,400]:
  t=Turbine(k);print(k,t.design,t.T,t.psi);t.generate()

