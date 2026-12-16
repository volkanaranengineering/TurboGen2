"""Constrained paired design using the previous stage equations and a geometry-dependent diffuser."""
from pathlib import Path
from math import *
import os,csv,json,shutil,itertools
os.chdir(Path(__file__).resolve().parent)
design={k:json.loads(Path(f'../final/TG{k}/design.json').read_text())['D'] for k in (200,400)}
cp=1004.5;R=287.;T=288.15;P=101325
def save(f,a):
 with open(f,'w',newline='') as fp:
  w=csv.DictWriter(fp,list(a[0]));w.writeheader();w.writerows(a)
def solve(k,s,r,geom,slip=.91,loss=.214):
 scale=sqrt(k/200);d=design[k]
 D=d['geometry']['compressor_D_m'];eye,hub,b,angle,ratio,taper=geom;eye*=scale/1000;hub*=scale/1000;b*=scale/1000
 nc=d['N_rpm']/sqrt(d['T2_R']/518.67);U=pi*D*nc*s/60
 w0=2.18*scale**2
 q=1+(.12 if r<2 else .155)*(r-2);w=w0*s*q
 A=pi*(eye**2-hub**2)*.94/4
 lo=0;hi=sqrt(1.4*R*T/1.2)
 for _ in range(50):
  cx=(lo+hi)/2;t=T-cx**2/(2*cp);rho=P/(R*T)*(t/T)**2.5
  if cx*rho*A<w:lo=cx
  else:hi=cx
 assert abs(cx*rho*A/w-1)<1e-7
 u1=U*eye/D;M=hypot(cx,u1)/sqrt(1.4*R*t)
 beta=degrees(atan2(u1,cx))
 cm=140
 for _ in range(60):
  ct=slip*U-cm*tan(radians(angle));H=U*ct
  t2=T+H/cp;ts=t2-(ct*ct+cm*cm)/(2*cp)
  fr=.080*U**2;gap=.32*(.00030*scale/b)*U**2
  inc=(.18 if q<1 else 1.3)*(q-1)**2*U**2+.20*max(M-1,0)**2*U**2
  li=fr+gap+inc
  pi2=(1+(H-li)/(cp*T))**3.5
  ps=P*pi2*(ts/t2)**3.5
  cmnew=w*R*ts/(ps*pi*D*b*.92)
  if abs(cmnew-cm)<1e-7:break
  cm=.55*cm+.45*cmnew
 assert abs(cmnew-cm)<1e-5
 loss=.214+.09*((ratio-1)/.6*9*scale/(b*1000)*2/(1+taper)-1)+.20*(taper-1)**2+.16*(max(hypot(ct,cm)/sqrt(1.4*R*ts)-1,0)**2-.177**2);ld=loss*(ct**2+cm**2)/2
 ideal=H-li-ld;pr=(1+ideal/(cp*T))**3.5
 return dict(speed=s,Rline=r,Wc=w,PR=pr,eta=ideal/H,Nref=nc,U=U,C1=cx,Mrel=M,beta1=beta,Cm2=cm,Cu2=ct,alpha2=degrees(atan2(ct,cm)),M2=hypot(ct,cm)/sqrt(1.4*R*ts),Euler=H,friction=fr,clearance=gap,offdesign=inc,diffuser=ld,PRimp=pi2,Ps2=ps,Tt2=t2,Ts2=ts,eye_mm=eye*1000,hub_mm=hub*1000,D_mm=D*1000,b_mm=b*1000)

old=(140.86545,50,9,10,1.6,1)
def shock(m):
 if m<=1:return 0.
 return 100*(1-(2.4*m*m/(.4*m*m+2))**3.5*(2.4/(2.8*m*m-.4))**2.5)
def stage(k,s,r,a,baseline=False):
 v=solve(k,s,r,a);ct=v['Cu2'];cm=v['Cm2'];tt=v['Tt2']
 coeff=v['diffuser']*2/(ct*ct+cm*cm)
 if baseline:
  coeff=.214;v['diffuser']=coeff*(ct*ct+cm*cm)/2
  v['eta']=1-sum(v[f] for f in ['diffuser','friction','clearance','offdesign'])/v['Euler']
  v['PR']=(1+v['eta']*v['Euler']/(cp*T))**3.5
 ratio,taper=a[-2:];area=pi*v['D_mm']*v['b_mm']*1e-6*ratio*taper*.96
 cu=ct/ratio;cr=cm/ratio
 for _ in range(32):
  ts=tt-(cr*cr+cu*cu)/(2*cp);ps=P*v['PR']*(ts/tt)**3.5;new=v['Wc']*R*ts/(ps*area)
  if abs(new-cr)<1e-6:break
  cr=new
 assert abs(new-cr)<1e-5
 v.update(Cp=(ps-v['Ps2'])/(P*v['PRimp']-v['Ps2']),loss=coeff,M3=hypot(cr,cu)/sqrt(1.4*R*ts),Cr3=cr,Cu3=cu,Ps3=ps,shock1=shock(v['Mrel']),shock2=shock(v['M2']))
 return v
def peak(k,s,a,base=False,coef=.18):
 # Maximum total pressure ratio on a continuous speed line. Independent of map edges.
 def val(q):
  v=stage(k,s,2+(q-1)/.12,a,base)
  return (v['PR']**(1/3.5)- (coef-.18)*(1-q)**2*v['U']**2/(cp*T))**3.5
 lo=.35;hi=1.
 for _ in range(29):
  x=lo+(hi-lo)/3;y=hi-(hi-lo)/3
  if val(x)<val(y):lo=x
  else:hi=y
 q=(lo+hi)/2
 return dict(speed=s,q=q,Wc=2.18*k/200*s*q,PR=val(q))
def search():
 result=[]
 for a in itertools.product([134,137,140.86545],[44,50],[9,10,11],[10,14,18,22],[1.55,1.6],[.9,1,1.1,1.2]):
  try:
   # Check full high-flow corner and three prior rated duties.
   corner=stage(200,1.06,3,a)
   pts=[stage(200,s,r,a) for s,r in [(.9,1.6642),(.95,1.9284),(1,2.0801)]]
   h=pts[-1]
   feasible=h['PR']>=5.62 and pts[0]['PR']>=4.22 and max(v['alpha2'] for v in pts)<75 and corner['Mrel']<1.34
   score=sum(2*v['Cp']-v['shock1']-v['shock2']+v['eta'] for v in pts)/3
   result.append(dict(zip(['eye','hub','width','back','ratio','taper'],a),score=score,feasible=int(feasible),sea_PR=pts[0]['PR'],**{f:h[f] for f in ['PR','eta','Mrel','M2','Cp','shock1','shock2','alpha2']}))
  except (AssertionError,ValueError,OverflowError):pass
 result.sort(key=lambda x:(x['feasible'],x['score']),reverse=True);save('candidates.csv',result)
 print(len(result),sum(x['feasible'] for x in result),result[0])
 return tuple(list(result[0].values())[:6])
if __name__=='__main__':
 a=search()
 for k in [200,400]:
  p=Path(f'TG{k}');p.mkdir(exist_ok=True)
  save(p/'compressor.csv',[stage(k,i/100,1+j/10,a) for i in range(84,107,2) for j in range(21)])
  curve=[peak(k,i/100,a) for i in range(84,107,2)]
  print(k,curve[3],curve[8],curve[-1])
  save(p/'peaks.csv',curve)

