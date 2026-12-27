"""TG200 Revision 4.2 hand checks: blades (creep, engine orders), containment ring, alternator bearing support, liner cooling, 28 V battery.
Run from anywhere: python3 checks_r4_2.py. First pass, not checked by a qualified engineer."""
import sys,json
from pathlib import Path
from math import *
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(Path(__file__).resolve().parent),str(ROOT/'turbogen2-design-r3-core/scripts'),str(ROOT/'turbogen2-design-r3-systems/scripts')]
import performance_r4_2 as perf
from base import point,machine,design
S=perf.S
def creep():
    """as blades.py: 3,000 h, 50 K extra, turbine 3 points worse. Kept on its safe side: Trel belongs to a turbine inlet of 1,219 K, the matched cycle gives 1,196 K"""
    from blades import blade,lmp_strength,TAPER,FILL
    t,_=design(200);e0=point(200,20000,20,**S);e=point(200,20000,20,eta=-.03,**S);w=45000*pi/30;o={}
    for q,tp,fl in zip(t.rows[1::2],TAPER,FILL):
        z=blade(q,w,1,tp,fl);T=q['Trel_K']*e['mixed_K']/e0['mixed_K']+50;a=lmp_strength(T,3000)[0]
        eq=lmp_strength(T,3000*2.5)[0]   # equiaxed: about 2.5 times shorter life at the same stress
        o[q['row']]=dict(metal_K=round(float(T)),stress_MPa=round(z['smid'],1),margin_DS=round(float(a/z['smid']),2),margin_equiaxed_estimate=round(float(eq/z['smid']),2),aerofoil_g=round(z['m']*1e3,2),cg_radius_mm=round(z['rcg']*1e3,1))
    return o
def orders():
    """beam modes per turn against orders. 16 equal pilots: orders 16, 32, ... only; 8 pilots gave 8, 16, 24, ..."""
    from vibration import modes,TAPER,FILL
    t,_=design(200);o={}
    for i,E in enumerate((95e9,102e9,108e9)):
        q=t.rows[1::2][i];m=[modes(q,1,TAPER[i],n,E,FILL[i]) for n in range(41400,45001,100)]
        F={('flap%d'%(k+1)):[round(float(f(a[0][k]/(n/60) for a,n in zip(m,range(41400,45001,100)))),2) for f in(min,max)] for k in(0,1)}
        F.update({('edge%d'%(k+1)):[round(float(f(a[1][k]/(n/60) for a,n in zip(m,range(41400,45001,100)))),2) for f in(min,max)] for k in(0,1)})
        gap=lambda b:min((0 if l<=x<=h else min(abs(x/l-1),abs(x/h-1))) for x in b for l,h in F.values())
        o[q['row']]=dict(per_turn_full_power_range=F,nearest_gap_pct_with_8_pilots=round(100*gap((8,16,24,32,40)),1),nearest_gap_pct_with_16_pilots=round(100*gap((16,32,48)),1),nearest_gap_pct_strut_orders_3_4_5=round(100*gap((3,4,5)),1))
    return o
def contain(cr):
    """energy method of safety.py with the masses drawn in the 3D model and the centre of mass of aerofoil and root together"""
    drawn=dict(R1=18.51,R2=22.96,R3=29.72);root_r=dict(R1=71.5,R2=69.5,R3=64.5);L=dict(R1=52,R2=52,R3=54);new=dict(R1=7.,R2=8.,R3=9.);old=dict(R1=6.,R2=7.,R3=8.5);o={}
    for k,m in drawn.items():
        a=cr[k]['aerofoil_g'];r=(a*cr[k]['cg_radius_mm']+(m-a)*root_r[k])/m
        need=lambda r_:sqrt(.5*m/1e3*(1.05*r_/1e3*45000*pi/30)**2/(L[k]/1e3*700e6))*1e3
        o[k]=dict(released_mass_g=m,cg_radius_mm=round(r,1),needed_mm=round(need(r),2),needed_if_all_at_aerofoil_cg_mm=round(need(cr[k]['cg_radius_mm']),2),before_mm=old[k],now_mm=new[k])
    return o
def damper(R,L,c,mu):return pi*mu*(R/1e3)*(L/1e3)**3/(c/1e3)**3
def alternator_support():
    try:import gmsh
    except Exception:sys.modules['gmsh']=type(sys)('gmsh')
    import dynamics,numpy as np
    seg,it,sup=dynamics.pma(1.)
    new=sorted([(0,15,32,14.4,200e9,7850),(15,39,35,14.4,200e9,7850),(39,42,41,14.4,200e9,7850),(42,54,35,14.4,200e9,7850),*[q for q in seg if q[4]and q[0]>0 and q[1]<290],(214,226,35,14.4,200e9,7850),(226,229,41,14.4,200e9,7850),(229,253,35,14.4,200e9,7850),(253,290,32,14.4,200e9,7850)])
    c={'%.1f mPa s'%(m*1e3):round(damper(33.2,14,.06,m)) for m in(2.5e-3,3.5e-3,6e-3)};cav={k:round(v/2) for k,v in c.items()};o=dict(damping_full_film_N_s_m=c,damping_cavitated_film_N_s_m=cav,at_gap_0_07_cavitated_2_5_mPa_s=round(damper(33.2,14,.07,2.5e-3)/2),at_gap_0_05_full_6_mPa_s=round(damper(33.2,14,.05,6e-3)))
    for K in(12.5e6,14.6e6,17e6):
        f,mt=dynamics.critical((new,it,sup),K,1.);n=np.linspace(5000,49500,50);z=np.array([dynamics.response((new,it,sup),K,min(cav.values())*(.06/.07)**3,1.,at,n)[0] for at in(134,290)])
        o['cage %.1f MN/m'%(K/1e6)]=dict(critical_of_rated=[round(float(x)/45000,3) for x in f],worst_response_um=round(float(z[:,:,0].max())),worst_bearing_force_N=round(float(z[:,:,1].max())))
    W=mt*9.81;o['static']=dict(rotor_kg=round(mt,2),deflection_at_6g_mm=round(6*W/2/14.6e6*1e3,4),stop_mm=.06,bar_stress_at_stop_MPa=round(6296*.06),axial_force_at_6g_N=round(6*W))
    return o
def liner_cooling():
    """three film slots on the outer liner, each fed by its own row of metering holes; cold side ribbed"""
    src=open(ROOT/'turbogen2-design-r4.1-core/scripts/checks_r4_1.py').read();src=src[src.index('SB=5.67e-8'):src.index('def main')].replace('dome=.35,Tz','hx=1.,dome=.35,Tz').replace('hc=.020','hc=hx*.020')
    g={};exec('from math import *\n'+src,g);r=point(200,0,0,**S);P=r['P3_kPa']*1e3;T=r['T3_K'];rho=P/287/T;v=sqrt(2*.03*P/rho);G=.7*rho*v
    n,d,s,D,px=4,1.6,1.5,.330,31.;mr=0
    nh=120;A=nh*pi/4*d*d*1e-6;m=G*A;Gs=m/(pi*D*s/1e3);Gg=r['air_kg_s']*.35/(pi*.265*.066);M=Gs/Gg
    mu=lambda T:1.85e-5*(T/300)**.67;eta=lambda x:.75*1.28*(mu(T)/mu(2150))**.15*(x/s)**-.2   # slot film correlation for M above 1.3 (Lefebvre), 25% taken off for turbulence
    o=dict(slots=n,holes_per_slot=nh,hole_mm=d,slot_height_mm=s,pitch_mm=px,air_per_slot_pct=round(100*m/r['air_kg_s'],2),air_total_pct=round(100*n*m/r['air_kg_s'],1),blowing_ratio=round(M,1),film_effectiveness_at_end_of_pitch=round(eta(px),2),mean=round(sum(eta(px*(i+.5)/20) for i in range(20))/20,2))
    dil=24*pi/4*13**2;cut=n*nh*pi/4*d*d*.7/.62;o['holes_16_per_row_mm']={k:round(sqrt(a/16*4/pi),1) for k,a in dict(outer_primary=24*pi/4*9**2,outer_dilution=dil-cut,inner_primary=24*pi/4*7**2,inner_dilution=24*pi/4*10**2).items()}
    W={}
    for q in((0,-20,0),(0,0,0),(0,20,0),(20000,20,0),(0,-20,-.06),(0,0,-.06),(20000,20,-.06)):
        z=point(200,q[0],q[1],eta=q[2],**S);f=o['film_effectiveness_at_end_of_pitch']
        W['%d ft, ISA%+d, turbine %+d points'%(q[0],q[1],100*q[2])]={k:round(g['liner'](z,film=f,tbc=3e-4,hx=h)['outer']) for k,h in(('smooth cold side',1),('ribs, heat transfer x 1.5',1.5))}|{'inner, coating only':round(g['liner'](z,tbc=3e-4)['inner'])}
    o['outer_liner_metal_C']=W;return o
def battery():
    start=2*38.7*1450/1e3;five=209.23+.08*300;run=68.71;heat=122.5/.7;tot=start+five+run+heat
    return dict(two_cold_starts_kJ=round(start,1),five_minutes_without_converter_kJ=round(five,1),run_on_kJ=run,oil_tank_heating_minus45_to_minus30_kJ=round(heat,1),total_kJ=round(tot),Wh_at_70pct_usable=round(tot/3.6/.7),without_oil_heating_Wh=round((tot-heat)/3.6/.7))
def all_checks():
    perf.use_inlet_loss(True);c=creep()
    return dict(blade_creep=c,blade_orders=orders(),containment=contain(c),alternator_support=alternator_support(),liner_cooling=liner_cooling(),battery_28V=battery())
if __name__=='__main__':print(json.dumps(all_checks(),indent=1,default=float))
