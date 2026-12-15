"""SI centrifugal stage solver and matched T-MATS project builder."""
from math import *
from pathlib import Path
import csv,os,json,shutil
os.chdir(Path(__file__).resolve().parent)
cp=1004.5;R=287.;T=288.15;P=101325
def save(f,a):
 with open(f,'w',newline='') as fp:
  w=csv.DictWriter(fp,list(a[0]));w.writeheader();w.writerows(a)
def solve(k,s,r,slip=.91,loss=.214):
 scale=sqrt(k/200);d=json.loads(Path(f'../final/TG{k}/design.json').read_text())['D']
 D=d['geometry']['compressor_D_m'];eye=.14086545*scale;hub=.050*scale;b=.009*scale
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
  ct=slip*U-cm*tan(radians(10));H=U*ct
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
 ld=loss*(ct**2+cm**2)/2
 ideal=H-li-ld;pr=(1+ideal/(cp*T))**3.5
 return dict(speed=s,Rline=r,Wc=w,PR=pr,eta=ideal/H,Nref=nc,U=U,C1=cx,Mrel=M,beta1=beta,Cm2=cm,Cu2=ct,alpha2=degrees(atan2(ct,cm)),M2=hypot(ct,cm)/sqrt(1.4*R*ts),Euler=H,friction=fr,clearance=gap,offdesign=inc,diffuser=ld,PRimp=pi2,Ps2=ps,Tt2=t2,Ts2=ts,eye_mm=eye*1000,hub_mm=hub*1000,D_mm=D*1000,b_mm=b*1000)
if __name__=='__main__':
 for k in (200,400):
  out=Path(f'TG{k}');out.mkdir(exist_ok=True)
  data=[solve(k,i/100,1+j/10) for i in range(84,107,2) for j in range(21)]
  save(out/'compressor.csv',data)
  print(solve(k,1,2))
  for s in (.9,1):print(s,[(round(a['Wc'],2),round(a['PR'],3),round(a['eta'],3)) for a in data if a['speed']==s and a['Rline'] in (1,1.5,2,2.5,3)])


