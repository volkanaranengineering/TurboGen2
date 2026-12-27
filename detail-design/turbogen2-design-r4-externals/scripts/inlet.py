"""Straight annular air inlet round the alternator (second inlet design): flow path, pressure loss, wakes at the impeller, icing heat, shell strength; pressure tube lag; rear speed probe temperature. TG200 mm, TG400 = x 1.41421."""
from base import *
from scipy.special import betainc
R=287.05
PL=dict(count=5,clock=(54,126,198,270,342),x=(20,355),thickness=18,taper_from=318)      # service plates, in line with and ending in the five bearing struts
def bez(P,n=3000):
    t=np.linspace(0,1,n)[:,None];P=np.array(P,float);return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]
OUTP=[(273,165),(363,165),(354,67),(394,67)]        # outer wall, from the rotor work (core scripts/eye.py)
HUBP=[(340,57.8),(355,57.8),(364,22),(394,22)]      # hub, from the independent reviewer
OC,HC=bez(OUTP),bez(HUBP)
def hub(x):
    if x<0:return 102*sqrt(max(0.,1-(x/60)**2))
    if x<=273.5:return 102.
    if x<=340:return 57.8+44.2*(1+cos(pi*(x-273.5)/66.5))/2
    return float(np.interp(x,HC[:,0],HC[:,1]))
def solid(x):
    a,b=PL['x']
    if x<a or x>b:return 0.
    if x<a+20:return PL['thickness']*sqrt(1-((a+20-x)/20)**2)
    if x>PL['taper_from']:return PL['thickness']*max(.05,1-((x-PL['taper_from'])/(b-PL['taper_from']))**1.5)
    return PL['thickness']
def outer(x):return 165. if x<=273 else float(np.interp(x,OC[:,0],OC[:,1]))
def stations(n=170):
    """x at mid passage, height across the flow, mean radius, area across the flow less plates (mm, mm2), path step"""
    a=np.linspace(-40,273,120);S=[(x,outer(x)-hub(x),(outer(x)+hub(x))/2) for x in a]
    hx=np.linspace(230,420,1900);H=np.c_[hx,[hub(min(x,394)) for x in hx]]
    for q in OC[::len(OC)//n]:
        d=np.hypot(*(H-q).T);k=d.argmin();S.append(((q[0]+H[k,0])/2,d[k],(q[1]+H[k,1])/2))
    S=np.array(S);S=S[S[:,0]<=394];A=np.array([(2*pi*r-5*solid(x))*h for x,h,r in S]);ds=np.r_[0,np.hypot(np.diff(S[:,0]),np.diff(S[:,2]))];return np.c_[S,A,ds]
AEYE=pi*(67.**2-22.**2);ST=stations();A273=float(np.interp(200,ST[:120,0],ST[:120,3]))
def eye_q(p,T,W):
    """dynamic pressure at the impeller eye over ambient pressure, compressible; W for TG200 size"""
    m=W*sqrt(R*T/1.4)/(AEYE*1e-6*p);M=.3
    for _ in range(60):M=m*(1+.2*M*M)**3
    return .7*M*M/(1+.2*M*M)**3.5,M
def table():
    return [dict(x=round(x,1),hub_r=round(hub(x),1),outer_r=round(outer(x),1),plate_thickness=round(solid(x),1),flow_area_mm2=round(float(np.interp(x,ST[:,0],ST[:,3])))) for x in(-40,-20,0,20,30,40,150,273,285,300,315,330,345,360,369,372,378,384,390,394)]
def loss(p,T,W,g=1,case=1):
    """total pressure loss fraction from the front flange to the impeller eye at x 394; case 0 low, 1 best estimate, 2 high"""
    s=sqrt(g);rho=p/R/T;V=[];fr=0;qe,M=eye_q(p,T,W/g);qe*=p
    for x,h,r,A,ds in ST:
        v=W/g/rho/(A*1e-6);V.append(v);P=(4*pi*r+(10*h if solid(x)>0 else 0))*1e-3;D=4*A*1e-6/P*s;Re=v*D*rho/1.75e-5;f=.0056+.5*Re**-.32;fr+=(1.,1.25,1.6)[case]*f*ds*1e-3*s/D*.5*rho*v*v
    qa=.5*rho*(W/g/rho/(A273*1e-6))**2;kc=(.01,.02,.04)[case]
    d=dict(front_lip_and_nose=(.02,.04,.08)[case]*qa,plate_form_drag=(.01,.02,.04)[case]*qa,friction=fr,contraction_to_the_eye=kc*qe,sensor_stems=(.02,.03,.05)[case]*qa,steps_joints_dirt=(.02,.05,.10)[case]*qa)
    tot=sum(d.values());return tot/p,max(V[:120]),{a:100*b/p for a,b in d.items()},qe/p,0,M
def side_ducts(p,T,W,g=1):
    """first inlet design, two side ducts and a plenum, with the lip factor of 1.0 the reviewer expects for its 5 mm radius (0.5 before); to the eye, with 0.05 of the eye dynamic pressure for the flat face and tight lip ahead of the impeller"""
    rho=p/R/T;o=[];qe=eye_q(p,T,W/g)[0]*p
    for kl in(.5,1.):o.append(sum(k*.5*rho*(W/g/rho/a)**2 for k,a in((.05+.10+.06,.0495),(.35,.05214),(kl,.0496),(.10,.0556)))/p+.05*qe/p)
    return o
def inlet(k):
    g=k/200;s=sqrt(g);o=dict(layout='straight annular inlet round the alternator',flow_path_TG200_mm=table());P=[]
    for ft in range(0,20001,5000):
        for c in(-20,0,20):
            r=point(k,ft,c,1.,.0033,1.0*g,1.67e3*(g if k==200 else .83*g));p,T=ambient(ft,c);W=float(r['air_kg_s']);L=[loss(p,T,W,g,i) for i in(0,1,2)];P.append((ft,c,W,L,side_ducts(p,T,W,g)))
    pick=dict(sea_level_ISA=[q for q in P if q[0]==0 and q[1]==0][0],highest=max(P,key=lambda q:q[3][1][0]))
    o['loss_pct']={n:dict(at=q[:2],low=100*q[3][0][0],best=100*q[3][1][0],high=100*q[3][2][0],eye_dynamic_pressure=100*q[3][1][3],eye_Mach=q[3][1][5],first_design_best=100*q[4][0],first_design_with_reviewers_lip_factor=100*q[4][1]) for n,q in pick.items()}
    q=pick['highest'];o['parts_pct_at_highest']=q[3][1][2];o['velocity_beside_alternator_highest_m_s']=q[3][1][1];o['allowance_in_cycle_pct']=1.0
    o['left_for_the_aircraft_intake_pct_at_highest']=dict(best=1.0-100*q[3][1][0],at_the_high_end=1.0-100*q[3][2][0]);o['wall_speed']=dict(outer_wall_peak_over_mean_at_eye=1.5,hub_peak_over_mean_at_eye=1.0,smallest_passage_over_eye_area_without_struts=1.05,smallest_with_struts=float(ST[:,3].min()/AEYE),method='axisymmetric frictionless solution by the independent reviewer')
    # wakes of the five plates at the impeller eye: two-dimensional wake momentum thickness, defect reduced by the contraction (u*U constant along a streamline)
    cd=.0085+.004;c=335.;th=cd*c/2;acc=(A273/AEYE)**2;pitch=2*pi*46/5;pr=2*pi*.5*(outer(330)+hub(330))/5;h=lambda n:2*100*th/pr/acc;q1=.1*h(5)/5
    o['uneven_flow_at_the_impeller']=dict(contraction_area_ratio=A273/AEYE,wake_momentum_thickness_mm=th,harmonic_of_axial_velocity_pct_of_mean={'5 per turn':h(5),'10 per turn, upper limit':h(10),'2, 3, 4, 6 and 7 per turn, if one plate differs by 10%':q1},limits_from_rotor_work_pct={'3, 4 and 6 per turn':1.0,'2, 5 and 7 per turn':3.0},target_3_4_6_pct=.5,note='hand estimate for even flow from the aircraft; the aircraft intake must meet the same limits together with this inlet')
    # icing: running wet, -20 C ISA at 5,000 ft
    r=point(k,5000,-20,1.,.0183,1.0*g,1.67e3*g);p,T=ambient(5000,-20);rho=p/R/T;W=float(r['air_kg_s']);lwc=.6e-3;dT=276-T;Q={}
    for n,ar,h in(('front lip',2*pi*.17*.06*g,150),('nose dome',.050*g,150),('plate front edges',5*.063*2*.030*g,170),('inlet pressure probes',2*.0012*g,250)):Q[n]=ar*h*dT/1e3
    Q['water caught, warmed']=.5*W/rho*lwc*4.2*dT;need=sum(Q.values());T3=float(r['T3_K']);m=.010*W;Po=2.5e5
    o['icing']=dict(air_C=T-273.15,liquid_water_g_m3=.6,heat_needed_kW=Q,heat_needed_total_kW=need,bleed_kg_s=m,bleed_C=T3-273.15,heat_in_bleed_kW=m*1.006*(T3-278),share_of_bleed_heat_needed_pct=100*need/(m*1.006*(T3-278)),metering_orifice_mm=sqrt(4/pi*m*sqrt(T3)/(.0404*Po*.8))*1e3)
    # shell and mount ring in Ti-6Al-4V: outside pressure 3 kPa suction, 30 kPa surge pulse from inside, 6 g with alternator and accessories on it; ring sized free, without help from the plates
    E,t,rr,Lb=110e9,1.2e-3*s,.1656*s,.212*s;M=(24+34+22)*g**1.5*6*9.81*.20*s;I=pi*rr**3*t;Fm=(135+52)*g**1.5*6*9.81/2/2/cos(radians(46));tr,hr=16e-3*s,13e-3*s
    o['shell']=dict(material='Ti-6Al-4V',thickness_mm=t*1e3,buckling_pressure_kPa=.92*E*(t/rr)**2.5/(Lb/rr)/1e3,surge_hoop_MPa=30e3*rr/t/1e6,bending_6g_MPa=M*rr/I/1e6,mount_arm_load_6g_kN=Fm/1e3,mount_ring_bending_free_ring_MPa=.145*Fm*rr/(tr*hr*hr/6)/1e6,mount_ring_with_1_5_factor_MPa=1.5*.145*Fm*rr/(tr*hr*hr/6)/1e6,note='loads assumed; frame analysis and proof of fire resistance under mount load needed')
    ti=4430.;shell=2*pi*rr*.406*s*t*ti;ring=2*pi*.173*s*tr*hr*ti;plates=5*2*.065*s*.33*s*.6e-3*s*ti;liner=2*pi*.102*.30*g*.8e-3*s*2700;hot=(.055+.050)*g*.6e-3*s*ti;insert=2*pi*.15*.11*g*1.2e-3*s*2700
    o['mass_kg']=dict(shell=shell,mount_ring=ring,plates=plates,liner=liner,nose_and_lip_ring=hot,contraction_insert=insert,flanges_joints_anti_ice=.25*(shell+plates+liner)+.2*g)
    L=.60*s;d=2.4e-3;Vs=.4e-6;pm,Tm=4.5e5,330.;mu=2e-5;vol=Vs+pi*d*d/4*L/2;o['P3_tube']=dict(length_m=L,bore_mm=2.4,viscous_lag_ms=1e3*128*mu*L*vol/(pi*d**4*pm),first_resonance_Hz=sqrt(1.4*R*Tm)/(4*(L+Vs/(pi*d*d/4))))
    # fast sensor on a 12 mm passage
    o['fast_P3_passage_resonance_kHz']=sqrt(1.4*R*478)/(4*.012)/1e3
    # rear speed probe: coil in the oil-wetted housing, mineral insulated stem through the hot strut
    k_,dp=15.,3.6e-3;Ai=pi*dp*dp/4;kc=.6*k_+.4*20;le=.030;hA=200*pi*dp*.015;Tg=561.;To=130.;Gc=kc*Ai/le;o['rear_probe']=dict(gas_C=Tg,oil_mist_C=To,coil_C=(hA*To+Gc*Tg)/(hA+Gc),coil_C_with_half_the_oil_cooling=(hA/2*To+Gc*Tg)/(hA/2+Gc))
    w=2*pi*45000/s/60;o['speed_signals']=dict(teeth=6,frequency_Hz_at_100pct=45000/s/10,frequency_Hz_at_125pct=45000/s/8,frequency_Hz_at_10pct=45000/s/100,rear_surface_speed_m_s={n:.0235*s*w*n/100 for n in(10,100)})
    # fuel to P3 ratio, steady, for the acceleration limit
    o['fuel_over_P3_kg_h_bar']={f'{ft} ft {c:+d} C load {int(100*L)}%':float(q['fuel_kg_h'])/float(q['P3_kPa'])*100 for ft,c,L in((0,0,1),(0,20,1),(20000,20,1),(0,0,.5)) for q in[point(k,ft,c,L,.0033,1.0*g,1.67e3*g)]}
    return o
if __name__=='__main__':
    import json
    for k in(200,400):print(k,json.dumps(inlet(k),indent=1,default=float))
