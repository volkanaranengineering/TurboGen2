"""Turbine flow path, geometry version 1. Meanline loss model and row equations are
those of aero/meanline.py; this version frees reaction, loading, axial velocity and
mean diameter per stage, and the coolant split per row."""
import sys,csv,json
from math import *
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[2]/'turbogen2-solver'))
R=287.;cp=1155.;g=cp/(cp-R);b=cp/R
def flux(m):return sqrt(g/R)*m*(1+(g-1)*m*m/2)**(-.5*(g+1)/(g-1))
def rowloss(M,Y):return 1+Y*.5*g*M*M/(1+.5*(g-1)*M*M)**b
def solveM(t,Y):
    lo,hi=0,1
    for _ in range(34):
        m=(lo+hi)/2
        if flux(m)/rowloss(m,Y)<t:lo=m
        else:hi=m
    if abs(flux(hi)/rowloss(hi,Y)-t)>1e-6:raise ValueError('capacity')
    return hi
class Turbine:
    """cfg: rpm, P4 Pa, w kg/s (gas incl. coolant), air, tc, power W, PR, s scale,
    split[6] of inlet air, Dm[3] m, psi[3] relative loading weights, rx[3] mean reaction, cx[6]"""
    def __init__(self,**c):
        self.__dict__.update(c);self.cool=[x*self.air/self.w for x in self.split]
        self.T=1200.
        for _ in range(30):
            lo,hi=.3,1.6
            for __ in range(50):
                f=(lo+hi)/2;r=self.march(self.w,1,f)
                if r['PR']<self.PR:lo=f
                else:hi=f
            T=self.T*self.power/r['power']
            if abs(T-self.T)<1e-7:break
            self.T=T
        self.f=f;self.design=self.march(self.w,1,f,True);self.rows=self.last
        self.nc=self.rpm/sqrt(self.T/288.15);self.factor=sqrt(self.T/288.15)/(self.P4/101325)
    def march(self,flow,speed,f=None,rec=False):
        P=self.P4;T=self.T;cw=0;cx=self.cx[0];w=flow*(1-sum(self.cool));pw=0
        if rec:self.last=[]
        for i,sp in enumerate(self.cool):
            rot=i%2;j=i//2;Dm=self.Dm[j];U=pi*Dm*self.rpm/60*speed;u=U*rot
            if i and not rot:cw*=self.Dm[j-1]/Dm      # free vortex between stages
            wc=flow*sp;w0=w;w+=wc;tin=T
            T=(T*w0+wc*self.tc)/w;P*=1-.30*wc/w;cw*=w0/w
            tr=T+(u*u-2*u*cw)/(2*cp);pr=P*(tr/T)**b;ang=atan2(cw-u,cx);cin=cw
            ch=(.022 if rot else .020)*self.s
            if f is not None:
                psi=self.psi[j]*f;rx=self.rx[j];cx=self.cx[i]
                cw=(1-rx-psi/2)*U if rot else (1-rx+psi/2)*U
                out=atan2(cw-u,cx);v=hypot(cx,cw-u);ts=tr-v*v/(2*cp);M=v/sqrt(g*R*ts);Y=.115
                for _ in range(9):
                    ps=pr/rowloss(M,Y)*(ts/tr)**b;A=w*R*ts/(ps*cx*.94);h=A/(pi*Dm)
                    Y=(.089 if rot else .068)+.035*ch/h+(.55*.00035*self.s/h if rot else 0)
                inc=0;Y0=Y
            else:
                q=self.rows[i];out=radians(q['exit_deg']);A=q['area_m2'];h=q['span_mm']/1000
                inc=ang-radians(q['entry_deg']);Y0=q['Y0'];Y=Y0+.85*sin(inc)**2
                M=solveM(w*sqrt(tr)/(pr*.94*A*cos(out)),Y);v=M*sqrt(g*R*tr/(1+(g-1)*M*M/2))
                cx=v*cos(out);cw=u+v*sin(out);ts=tr-v*v/(2*cp);ps=pr/rowloss(M,Y)*(ts/tr)**b
            work=u*(cin-cw);pw+=w*work;T-=work/cp;P=ps*(T/ts)**b
            if rec:self.last.append(dict(row=['V1','R1','V2','R2','V3','R3'][i],flow=w,coolant=wc,Tin_K=tin,Tout_K=T,Trel_K=tr,
                Pout_kPa=P/1e3,static_K=ts,static_kPa=ps/1e3,entry_deg=degrees(ang),exit_deg=degrees(out),Cax=cx,Ctheta_in=cin,Ctheta_out=cw,
                Mach=M,Y0=Y0,Y=Y,power_kW=w*work/1e3,area_m2=A,Dm_mm=Dm*1e3,span_mm=h*1e3,hub_mm=(Dm-h)*1e3,tip_mm=(Dm+h)*1e3,U=U,turn=degrees(abs(out-ang))))
        tm=self.T*(1-sum(self.cool))+self.tc*sum(self.cool);ratio=self.P4/P
        return dict(PR=ratio,eta=pw/(flow*cp*tm*(1-ratio**(-1/b))),power=pw,Tout=T,P5=P)
    def operating(self,pr,n,rec=False):
        lo,hi=.42*self.w,1.4*self.w
        for _ in range(38):
            w=(lo+hi)/2
            try:v=self.march(w,n)['PR']
            except ValueError:v=1e6
            if v<pr:lo=w
            else:hi=w
        r=self.march(lo,n,rec=rec);return dict(Wc=lo*self.factor,**r)
def report(t):
    print('T4mix-in %.1f eta %.4f f %.3f'%(t.T,t.design['eta'],t.f))
    for q in t.rows:
        hub=q['hub_mm'];tip=q['tip_mm'];A=pi/4*(tip**2-hub**2)*1e-6
        ex=''
        if q['row'][0]=='R':
            i=t.rows.index(q);hin=t.rows[i-1]['hub_mm'];rh=(hub+hin)/2;j=i//2
            ex='AN2 %.2e Rhub %.3f h/t %.3f sig0 %.0f'%(A*1550.003*t.rpm**2,1-(1-t.rx[j])*(q['Dm_mm']/rh)**2,hub/tip,2*pi*8540*A*(t.rpm/60)**2/1e6)
        print(q['row'],'span %.1f hub %.1f tip %.1f M %.3f in %.1f out %.1f turn %.0f Trel %.0f Ps %.1f'%(q['span_mm'],hub,tip,q['Mach'],q['entry_deg'],q['exit_deg'],q['turn'],q['Trel_K'],q['static_kPa']),ex)
if __name__=='__main__':
    base=dict(rpm=45000,P4=254.94e3+63.3,w=1.0599806976627737,air=1.0373312,tc=485.9,power=447431.27,PR=5.2903125,s=1.)
    old=[.013,.015,.008,.010,.004,.005]
    base['P4']=36.985248*6894.757
    t=Turbine(**base,split=old,Dm=[.170942]*3,psi=[1]*3,rx=[.5]*3,cx=[205]*6);report(t)
    new=[.013,.006,.003,.003,0,0]
    for name,k in {
      'A':dict(Dm=[.170942,.174,.180],psi=[1,.95,.78],rx=[.5,.54,.6],cx=[205,210,220,235,255,275]),
      'B':dict(Dm=[.170942,.176,.186],psi=[1.05,1.0,.75],rx=[.48,.54,.60],cx=[205,215,230,250,270,290]),
      'C':dict(Dm=[.168,.176,.186],psi=[1.1,1.0,.72],rx=[.46,.54,.6],cx=[200,210,225,245,265,285])}.items():
        print(name);t=Turbine(**base,split=new,**k);report(t)
