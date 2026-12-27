"""Oil system: heat to oil, jet sizes, pumps, tank, cold start. Bearing loss from NASA TP-1808 fig. 7 (35 mm bore, jet lubricated)."""
from base import *
NQ=[.58,.76,1.3,1.9];NP=[.78,.79,.82,.97]      # L/min, kW read from the jet curves near 47,500 rpm
SEAL_IN,SEAL_OUT=.00042,.0013     # kg/s per seal on TG200: carbon ring to the housing (0.035 mm), labyrinth to the engine side (0.12 mm), 15 kPa
def bearing(q,k,rpm):
    """scaling: speed exponent 1.7 from the same figure; TG400 by dm^3 n^(5/3) (viscous torque law), flow scaled with loss"""
    r=1. if k==200 else (65/48.5)**3*(1/sqrt(2))**(5/3)
    return r*float(np.interp(q/r,NQ,NP))*(rpm/(1 if k==200 else 1/sqrt(2))/47500)**1.7
OIL_G=900.
def oil(k):
    g=k/200;s=sqrt(g);rpm=45000/s;r=1. if k==200 else 1.35;o={}
    flow=dict(pma_front=.8*r,pma_rear=.8*r,core_front=1.2*r,core_aft=1.6*r);damp=.2*g
    loss={n:bearing(q,k,rpm) for n,q in flow.items()}
    # hot sump: wall heat through a shield, seal air at compressor exit temperature, shaft conduction
    wall=.035*g*25*(840-420)/1e3;air=2*SEAL_IN*g*1.006*(504-390);shaft=.15*s;extra=dict(wall_kW=wall,seal_air_kW=air,shaft_kW=shaft)
    heat=dict(loss);heat['core_aft']+=wall+air+shaft;heat['core_front']+=air
    tot=sum(heat.values());Q=sum(flow.values())+4*damp;rho=oil_rho(90);m=Q/6e4*rho
    o.update(bearing_flow_L_min=flow,damper_flow_L_min=damp,bearing_loss_kW=loss,hot_sump_extra_kW=extra,heat_kW=heat,heat_total_kW=tot,heat_design_kW=1.3*tot,total_flow_L_min=Q,total_mass_flow_kg_s=m)
    o['supply_C']=90;o['return_C_nominal']=90+tot*1e3/m/OIL_CP;o['return_C_design']=90+1.3*tot*1e3/m/OIL_CP
    o['aft_sump_out_C_design']=90+1.3*heat['core_aft']*1e3/((flow['core_aft']+damp)/6e4*rho*OIL_CP)
    v=20.;o['jet_dp_bar']=.5*rho*(v/.95)**2/1e5
    o['jet_mm']={n:sqrt(4*(q/6e4/2)/(v*.68)/pi)*1e3 for n,q in flow.items()}            # two jets per bearing
    qp=1.5*Q;o['pressure_element_L_min']=qp
    sc={n:(4 if n=='core_aft' else 3)*(q+damp) for n,q in flow.items()};o['scavenge_L_min']=sc
    pr=5000/s;o['pump_rpm']=pr;o['pump_cc_rev']=dict(pressure=qp*1e3/pr/.9,**{n:q*1e3/pr/.85 for n,q in sc.items()})
    o['pump_input_W']=qp/6e4*5e5/.45+sum(sc.values())/6e4*1.0e5/.40
    # line loss, longest feed 1.1 m x scale, 6 mm bore x scale
    def dp(T,q,L,d):
        nu=float(oil_cSt(T))*1e-6;V=q/6e4/(pi*d*d/4);Re=V*d/nu;f=64/Re if Re<2300 else .316/Re**.25;return f*L/d*.5*oil_rho(T)*V*V/1e5
    qa=flow['core_aft']+damp;o['aft_feed_dp_bar']={T:dp(T,qa,1.1*s,.006*s) for T in(90,40,0,-20,-30,-40)}
    lo=-50.
    while dp(lo,.3*qa,1.1*s,.006*s)>2.:lo+=1
    o['coldest_start_C_at_30pct_flow_2bar']=lo
    tank=4.84 if k==200 else .245*.209*.165*1e3;o['tank_internal_L']=tank;fill=.74*tank;o['oil_fill_L']=fill;o['dwell_s']=fill/Q*60;o['expansion_and_foam_pct']=100*(1-.74);o['usable_L']=.45*fill;o['hours_at_consumption']=.45*fill/(.10*g)
    o['oil_growth_-40_to_120_pct']=100*(oil_rho(-40)/oil_rho(120)-1)
    # squeeze film damper, 2 bar at a central groove: open ends against piston rings whose end gaps set the flow (viscosity 6 mPa s)
    D,c,Lh=.072*s,(.15 if k==200 else .212)*1e-3,.007*s
    o['damper_clearance_mm']=c*1e3;o['damper_open_end_flow_L_min_each']=2*pi*D*c**3*2e5/(12*.006*Lh)*6e4
    o['damper_ring_gap_mm']=damp/6e4/2/(.6*sqrt(2*2e5/rho))/c*1e3      # one end gap per ring, two rings, orifice flow
    # vents: air from two carbon rings per core housing, separator at the tank
    def vent(P,d,L,mult=1.,K=5.):
        r=P/287/390;v=mult*2*SEAL_IN*g/r/(pi*d*d/4);return (mult*2*SEAL_IN*g/r*6e4,v,.5*r*v*v*(.03*L/d+K)/1e3)
    d=.0104*s;o['vent_bore_mm']=d*1e3;o['vent']={n:dict(zip(('air_L_min','velocity_m_s','housing_pressure_above_ambient_kPa'),vent(P,d,1.5*s,m))) for n,P,m in(('sea level',101325,1),('20,000 ft',46600,1),('20,000 ft, rings worn to 3 x flow',46600,3))}
    o['seal_supply_kPa_above_ambient']=15;o['seal_supply_air_kg_s']=4*(SEAL_IN+SEAL_OUT)*g
    va=4*SEAL_IN*g/(46600/287/390)*3600;o['oil_loss_at_2_g_m3_L_h']=va*2/OIL_G
    o['tank_heater_kJ_-45_to_-30']=(fill*.98*2.0+2.3*g**.8*.5)*15;o['tank_heater_W']=300*g**.8;o['tank_heater_min']=o['tank_heater_kJ_-45_to_-30']/o['tank_heater_W']/.7*1e3/60
    # oil film heating budget against the shaft drag already in the cycle
    o['shaft_loss_kW']=sum(loss.values());o['shaft_loss_in_cycle_kW']=(333.333+1000)*g/1e3
    return o
if __name__=='__main__':
    import json
    for k in(200,400):print(k,json.dumps(oil(k),indent=1,default=float))
