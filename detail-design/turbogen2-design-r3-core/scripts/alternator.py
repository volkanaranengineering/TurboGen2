"""Four-pole surface-magnet alternator, first-pass sizing. SI."""
import numpy as np,json
from math import *
MU=4e-7*pi
def b1(p,ry,rm,rs,L,Br,mur,arc,n=1600):
    """fundamental radial flux density at the stator bore from radially magnetised arcs; iron yoke and stator infinitely permeable.
    1-D FE for scalar potential phi(r)cos(p theta): div(mu grad phi)=div(M mu0)"""
    r=np.linspace(ry,rs,n+1);h=r[1]-r[0];c=(r[1:]+r[:-1])/2
    mu=np.where(c<rm,mur,1.);M=np.where(c<rm,Br/MU*4/pi*sin(arc*pi/2),0)
    K=np.zeros((3,n+1));f=np.zeros(n+1);k=mu*c/h;g=mu*p*p*h/c/4
    from scipy.linalg import solve_banded
    d=np.zeros(n+1);d[:-1]+=k+g;d[1:]+=k+g;o=-k+g
    f[:-1]-=M*c;f[1:]+=M*c
    K[0,1:]=o;K[1]=d;K[2,:-1]=o
    # phi=0 on both iron faces
    K[1,0]=K[1,-1]=1;K[0,1]=0;K[2,-2]=0;f[0]=f[-1]=0
    x=solve_banded((1,1),K,f);return MU*(-(x[-1]-x[-2])/h*1)
def machine(k):
    if k==200:g=dict(ry=.035,rm=.040,rsl=.044,rs=.045,L=.160,ri=.016,rpm=45000,V=400,S=36,turns=6,cond=2,paths=2,slot=.018,yoke=.0105,lam=1e-4)
    else:g=dict(ry=.0495,rm=.0566,rsl=.0622,rs=.0636,L=.210,ri=.0225,rpm=45000/sqrt(2),V=800,S=36,turns=9,cond=6,paths=4,slot=.0255,yoke=.0145,lam=1e-4)
    return g
def size(k,I_rms):
    g=machine(k);p=2;w=g['rpm']*pi/30;we=p*w;S,L,R=g['S'],g['L'],g['rs'];Pdc=k*1e3
    Br=1.10*(1-.00035*130)                                  # Sm2Co17 at 150 C
    # carter-corrected bore for slot openings
    B=b1(p,g['ry'],g['rm'],R*1.0+.0002,L,Br,1.05,.90)
    q=S/6/p;kd=sin(pi/6)/(q*sin(pi/6/q));cp=8/9;kw=kd*sin(cp*pi/2);N=g['turns']
    lam=2*kw*N*B*R*L/p;E=lam*we;Ke=sqrt(3)*E/g['rpm']
    pitch=2*pi*R/S;tooth=.46*pitch;Rs=R+g['slot'];Aslot=pi*((Rs-.001)**2-(R+.001)**2)/S-tooth*(g['slot']-.002)
    Acond=.40*Aslot/g['cond'];rm=R+g['slot']/2;arc=cp*2*pi/4*rm;end=1.25*arc+.022
    ohm=2.6e-8*2*N*(L+end)/(Acond*g['paths'])
    Irms=I_rms;J=Irms/g['paths']/Acond;Pcu=3*Irms**2*ohm*1.35
    geff=R-g['ry'];Lm=1.5*4/pi*MU*(N*kw)**2*2*R*L/(p*p*geff)/2*2/2   # radial-gap magnetising inductance with 3-phase factor
    Lsl=2*MU*N*N*L*1.6/(p*q);Le=.25*MU*N*N*2*end/(p*q)*1.2;Ls=Lm+Lsl+Le
    Btooth=B*pitch/(tooth*.95);By=B*R/p/(g['yoke']*.95)
    Rso=Rs+g['yoke'];rho=7650
    mt=S*tooth*g['slot']*L*rho*.95;my=pi*(Rso**2-Rs**2)*L*rho*.95;fe=we/2/pi
    spec=lambda b:(.012*fe*b**1.8+1.9e-5*(fe*b)**2*(g['lam']/1e-4)**2/1)     # W/kg, 0.10 mm 6.5% Si class; ~19 W/kg at 1 T 1 kHz
    Pfe=1.7*(mt*spec(Btooth)+my*spec(By))
    # rotor
    mr=lambda a,b,d:pi*(a*a-b*b)*L*d
    m=dict(yoke=mr(g['ry'],g['ri'],7850),magnet=mr(g['rm'],g['ry'],8300)*.9,sleeve=mr(g['rsl'],g['rm'],1600)+mr(g['rm'],g['ry'],2700)*.1)
    Jr=m['yoke']*(g['ry']**2+g['ri']**2)/2+m['magnet']*(g['ry']**2+g['rm']**2)/2+m['sleeve']*(g['rm']**2+g['rsl']**2)/2
    om=1.2*w;rc=(g['ry']+g['rm'])/2;pm=8300*rc*(g['rm']-g['ry'])*om**2
    t=g['rsl']-g['rm'];own=1600*((g['rm']+g['rsl'])/2)**2*om**2;hoop=pm*1.15*(g['rm']+t/2)/t+own
    Tm=Pdc/w
    windage=pi*1.1*.0021*w**3*g['rsl']**4*L*1.5
    # phase limit at 95 percent modulation
    def op(frac,P):
        W=we*frac;EE=lam*W;Iq=P/(1.5*EE);X=W*Ls;Vm=.95*g['V']/sqrt(3)
        v=sqrt(max(Vm**2-(X*Iq)**2,0));Id=min(0,(v-EE)/X);return dict(speed_frac=frac,E_LLpk=sqrt(3)*EE,Irms=hypot(Id,Iq)/sqrt(2),Id_pk=Id,feasible=Vm>X*Iq)
    cu=S*g['cond']*Acond*(L+end)*8960
    out=dict(kW=k,poles=4,slots=S,f_Hz=fe,B1_T=B,kw=kw,Ke=Ke,E_LLpk_rated=sqrt(3)*E,E_110=1.1*sqrt(3)*E,E_120=1.2*sqrt(3)*E,I_used=Irms,J_A_mm2=J/1e6,R_mohm=ohm*1e3,L_uH=Ls*1e6,Isc_rms=E/(we*Ls)/sqrt(2),Pcu_kW=Pcu/1e3,Pfe_kW=Pfe/1e3,windage_kW=windage/1e3,Btooth=Btooth,Byoke=By,end_half_turn_mm=end*1e3,copper_kg=cu,iron_kg=mt+my,rotor=m,rotor_kg=sum(m.values()),J_kgm2=Jr,sleeve_t_mm=t*1e3,magnet_pressure_120_MPa=pm/1e6,sleeve_hoop_120_MPa=hoop/1e6,stator_od_mm=2e3*Rso,shear_kPa=Tm*1.08/(2*pi*R*R*L)/1e3,A_kA_m=6*N*Irms/(2*pi*R)/1e3,ops=[op(1,Pdc*1.055),op(.9,Pdc*1.055)],geom=g)
    return out
if __name__=='__main__':
    # field solver check against the no-curvature limit
    print('check',b1(1e-6,1.0,1.005,1.010,1,1.,1.,1.),4/pi*.5)
    for k in(200,400):
        r=size(k,538 if k==200 else 538);print(json.dumps({a:(round(b,4) if isinstance(b,float) else b) for a,b in r.items()},indent=None,default=float))
