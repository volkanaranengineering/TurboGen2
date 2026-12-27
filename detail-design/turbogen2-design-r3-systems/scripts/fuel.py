"""Fuel system sizing."""
from base import *
def _try(*a):
    k,ft,c,L,g=a
    try:return point(k,ft,c,L,bleed=.004,extra_kW=1.5*g,drag_W=1.7e3*g)
    except(NoMatch,ValueError):return None
def fuel(k):
    g=k/200;s=sqrt(g);o={}
    env=[]
    for ft in range(0,20001,5000):
        for c in(-20,0,20):
            for eta in(0,-.06):
                for L in(1,):
                    try:env.append((L,eta,ft,c,point(k,ft,c,L,bleed=.004,extra_kW=1.5*g,drag_W=1.7e3*g,eta=eta)))
                    except(NoMatch,ValueError):pass
    full=max(float(e[4]['fuel_kg_h']) for e in env if e[0]==1);new=max(float(e[4]['fuel_kg_h']) for e in env if e[0]==1 and e[1]==0)
    lo=26*g     # floor held by the controller; the cycle model is not valid at such low load
    P3=max(float(e[4]['P3_kPa']) for e in env)
    o.update(max_new_engine_kg_h=new,max_worn_engine_kg_h=full,min_flight_idle_kg_h=lo,P3_max_kPa=P3)
    des=1.2*full;o['design_flow_kg_h']=des                                    # 20 % acceleration margin
    start=12*g;o['start_flow_kg_h']=start
    q=des/fuel_rho(55)/60*1e3;o['pump_L_min_hot']=q
    rpm=6000/s;disp=q*1e3/rpm/.88;o.update(pump_rpm=rpm,pump_cc_rev=disp)
    # discharge pressure build-up, bar gauge
    dp=dict(burner=P3/100-1.013,main_injector=6.0,injector_check_valve=.3,pressurising_valve=1.5,manifold_and_feed=.4,shutoff_and_staging=.9,flow_meter=.3)
    o['pressure_build_up_bar']=dp;pd=sum(dp.values());o['pump_discharge_bar_g']=pd;o['relief_bar_g']=20.
    hyd=q/6e4*(pd+.5)*1e5;o['pump_input_W']=hyd/.45
    valid=[float(p['fuel_kg_h']) for ft in range(0,20001,5000) for c in(-20,0,20) for L in(.05,.1,.15,.2,.25) for p in[_try(k,ft,c,L,g)] if p is not None and p['valid']];o['lowest_flow_valid_point_kg_h']=min(valid)
    o['staging']=dict(main_opens_rising_kg_h=22*g,main_closes_falling_kg_h=18*g,lowest_flight_flow_set_by_controller_kg_h=26*g,ring_fill_extra_kg_h=20*g,ring_fill_s=pi*(6*s)**2/4*pi*392*s/1e6*.79/(20*g)*3600)
    o['inlet']=dict(fuel='Jet A-1 (freezing point -47 C) or JP-8; not Jet A',min_abs_bar=1.2,max_abs_bar=4.0,pump_inlet_abs_bar_with_blocked_filter=1.2-.35-.10)
    # valve bore for 0.3 bar at design flow
    m=des/3600;A=m/(.7*sqrt(2*780*.3e5));o['shutoff_bore_mm']=sqrt(4*A/pi)*1e3
    # nozzles: 8 pilot tips in alternate injectors, main circuit in all 16; one pressurising valve (1.5 bar) ahead of the main manifold
    dpil=.28*s;Cp=8*.35*pi*(dpil/1e3)**2/4*sqrt(2*800*1e5)*3600          # kg/h per sqrt(bar)
    f7=lambda x:Cp*sqrt(x+1.9)
    Cm=(des-f7(6.))/sqrt(6.);o.update(pilot_nozzles=8,pilot_orifice_mm=dpil,pilot_dp_at_start_bar=(start/Cp)**2,pilot_only_max_kg_h=Cp*sqrt(11),pilot_flow_at_max_kg_h=f7(6.))
    A=Cm*sqrt(6)/16/3600/(.7*sqrt(2*780*6e5));o['main_metering_orifice_mm']=sqrt(4*A/pi)*1e3
    def split(f):
        lo_,hi=0.,12.
        for _ in range(60):
            x=(lo_+hi)/2
            if Cm*sqrt(x)+f7(x)<f:lo_=x
            else:hi=x
        return x
    head=790*9.81*.392*s/1e5;o['split']={}
    for f in(26*g,35*g,50*g,75*g,100*g,des):
        x=split(f);mn=Cm*sqrt(x);o['split'][round(f)]=dict(main_dp_bar=x,pilot_share_pct=100*f7(x)/f,main_unevenness_from_head_pct=100*(head/2)/x/2 if x>0 else None)
    mn=des-f7(6.)
    # manifolds
    d_m,d_p=6*s,4*s;v=lambda d,f:f/3600/780/(pi*d*d/4e6);o['main_manifold_velocity_m_s']=v(d_m,mn/2);o['feed_velocity_m_s']=v(6*s,mn);o['inlet_velocity_m_s']=v(10*s,des)
    vol=(pi*d_m**2/4+pi*d_p**2/4)*pi*392*s/1e3;o['fuel_in_manifolds_mL']=vol
    # fuel heater: oil side from oil.py result about 115 C in
    from oil import oil as oilsys
    ol=oilsys(k);Co=ol['total_mass_flow_kg_s']*OIL_CP
    UA=20*g;
    def hx(mf,tf,to):
        cf=mf/3600*FUEL_CP;cmin,cmax=min(cf,Co),max(cf,Co);N=UA/cmin;r=cmin/cmax;e=(1-exp(-N*(1-r)))/(1-r*exp(-N*(1-r))) if r<.999 else N/(1+N)
        Q=e*cmin*(to-tf);return Q,tf+Q/cf
    o['heater_UA_W_K']=UA
    r=float(point(k,20000,-20)['fuel_kg_h']);Q,t=hx(r,-44.6,110);o['heater_cold']=dict(flow=r,fuel_in_C=-44.6,fuel_out_C=t,kW=Q/1e3)
    r=26*g;Q,t=hx(r,-44.6,95);o['heater_cold_idle']=dict(flow=r,fuel_out_C=t,kW=Q/1e3)
    r=float(point(k,0,20)['fuel_kg_h']);Q,t=hx(r,50,115);o['heater_hot']=dict(flow=r,fuel_in_C=50,fuel_out_C=t,kW=Q/1e3)
    r=26*g;Q,t=hx(r,50,115);o['heater_hot_idle']=dict(flow=r,fuel_out_C=t,kW=Q/1e3)
    return o
if __name__=='__main__':
    import json
    for k in(200,400):print(k,json.dumps(fuel(k),indent=1,default=float))
