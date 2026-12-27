"""Coolant loop, radiator and fans; oil/coolant exchanger."""
from base import *
RHO,CP=1052.,3340.     # 60/40 ethylene glycol and water near 78 C; freezes near -52 C
def heat(k,ft,dC,o):
    r=point(k,ft,dC,1,bleed=.004,extra_kW=1.5*k/200,drag_W=1.7e3*k/200)
    aux=.45*k/200      # power converter and coolant pump losses
    return float(r['generator_loss_kW']),float(r['rectifier_loss_kW']),aux
def radiator(k,V,P,Tair,Tin,mc,face=None):
    """louvred-fin core, 45 mm deep x scale; air side h from j-factor correlation scaled as V^0.5"""
    g=k/200;A=face or .58*.30*g;v=V/A;rho=P/(287.05*Tair);m=rho*V
    depth=.045*(1 if k==200 else 1.0);alpha=1100.;h=95*(rho*v/4.6)**.5;UAa=h*.85*alpha*depth*A;UA=1/(1/UAa+.15/(95*.85*alpha*depth*A))
    Ca,Cc=m*1006,mc*CP;cm,cx=min(Ca,Cc),max(Ca,Cc);N=UA/cm;c=cm/cx;e=1-exp((exp(-c*N**.78)-1)*N**.22/c)
    dp=22.*(rho*v/4.6)**1.6*(1.15/rho)*(4.6/4.6)*3.0
    return e*cm*(Tin-Tair),m,v,dp,e
def cooling(k):
    from oil import oil
    g=k/200;ol=oil(k);o={};qoil=ol['heat_total_kW'];fuelkW=1.3*g      # heat taken by the fuel in hot conditions, fuel.py
    flow=35*g;mc=flow/6e4*RHO;o['coolant_flow_L_min']=flow;pts=[]
    for ft,dC in((0,20),(0,0),(10000,20),(20000,20),(0,-20)):
        G,Rr,aux=heat(k,ft,dC,ol);Q=1.10*(G*.93+Rr+aux+max(0,1.0*(qoil-fuelkW)))     # 7 % of alternator loss leaves by the rotor gap air
        P,T=ambient(ft,dC);lo,hi=.02,4*g
        for _ in range(50):
            V=(lo+hi)/2;Tin=273.15+75+Q*1e3/(mc*CP);q,m,v,dp,e=radiator(k,V,P,T,Tin,mc)
            if q<Q*1e3:lo=V
            else:hi=V
        dpt=dp+.5*P/(287*T)*v*v*1.5+40;pts.append(dict(ft=ft,dC=dC,heat_kW=Q,air_C=T-273.15,air_out_C=T-273.15+Q*1e3/m/1006,air_m3_s=V,face_m_s=v,static_Pa=dpt,effectiveness=e,fan_W=V*dpt/.40,coolant_in_C=Tin-273.15))
    o['points']=pts;o['coolant_rise_K']=pts[0]['coolant_in_C']-75
    w=max(pts,key=lambda p:p['fan_W']);o['fan_design']=dict(total_m3_h=1.1*w['air_m3_s']*3600,static_Pa=1.2*w['static_Pa'],input_W=1.3*w['fan_W'])
    d=.019*sqrt(g);v=flow/6e4/(pi*d*d/4);q=.5*RHO*v*v;Re=v*d/1.0e-6;f=.316/Re**.25
    parts=dict(lines=(f*3.5*sqrt(g)/d+12)*q/1e5,alternator_jacket=.20,rectifier_plate=.18,converter_and_brake_plate=.10,oil_cooler=.08,radiator=.12)
    o['loop_dp_bar']=parts;o['loop_dp_total_bar']=sum(parts.values());o['line_velocity_m_s']=v;o['pump_W']=flow/6e4*1.2*sum(parts.values())*1e5/.35
    # oil cooler, oil 115-125 C in, 90 C out, coolant about 84 C in
    mo=ol['total_mass_flow_kg_s'];Qo=1.3*qoil;ti=90+Qo*1e3/mo/OIL_CP;tci=75+(pts[0]['coolant_in_C']-75)*.75;tco=tci+Qo*1e3/mc/CP
    a,b=ti-tco,90-tci;o['oil_cooler']=dict(heat_kW=Qo,oil_in_C=ti,oil_out_C=90,coolant_in_C=tci,coolant_out_C=tco,lmtd_K=(a-b)/log(a/b),UA_W_K=Qo*1e3/((a-b)/log(a/b)))
    return o
if __name__=='__main__':
    import json
    for k in(200,400):print(k,json.dumps(cooling(k),indent=1,default=float))
