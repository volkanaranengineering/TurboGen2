"""Start, overspeed and brake resistor checks."""
from base import *
def J(k):s=sqrt(k/200);return .0465*s**5,.0062*s**5
AUX=1450.                       # W, pumps, controller, exciters and fan during start, TG200
def start(k,Tmax=12.,Pmax=15e3,cutout=.55,ff=1.,bus=.90):
    """compressor power Pc0 n^2.8, bearing drag, turbine power relative to compressor power after light-off (assumed curve)"""
    g=k/200;s=sqrt(g);w0=45000/s*pi/30;Jt=sum(J(k));Pc0=348e3*g/.93**2.8;w=1.;t=E=0;dt=2e-3;lit=None;tmax=Tmax*s**3;log_=[];pk=0
    while t<120 and w<.90*w0:
        n=w/w0;Ts=min(tmax,Pmax*g/w) if n<cutout else 0
        drag=Pc0*n**2.8/w+3.0e3*g*n**.7/w0*ff
        if lit is None and n>=.12:lit=t
        rel=0 if lit is None or t<lit+1.5 else np.interp(n,[.10,.20,.30,.42,.60,.9],[.25,.55,.80,1.0,1.14,1.20])*min(1,(t-lit-1.5)/2)
        a=(Ts+Pc0*n**2.8/w*rel-drag)/Jt
        if a<=0 and t>1:return dict(hung_at_pct=100*n)
        P=Ts*w;pk=max(pk,P);E+=(P/bus+AUX*g)*dt;w+=a*dt;t+=dt
    return dict(time_s=t,light_off_s=lit,peak_shaft_kW=pk/1e3,battery_kJ=E/1e3,start_torque_Nm=tmax)
def crank(k,n,Tmax=12.):
    g=k/200;s=sqrt(g);w=n*45000/s*pi/30;Pc0=348e3*g/.93**2.8;return (Pc0*n**2.8+3e3*g*n**1.7)/w,(Pc0*n**2.8+3e3*g*n**1.7)/1e3
def run(k,trip=None,delay=0.,tau=.08,brake=None,cut=None,core_only=False,chop=None,T=4.,n0=1.):
    """trip: speed fraction that starts the independent shut-off; cut: fixed time of fuel cut; brake=(delay,power); chop=(time) controller drops fuel to idle"""
    P=k/200;s=sqrt(P);Jc,Jp=J(k);Jj=Jc+(0 if core_only else Jp);w0=45000/s*pi/30;w=w0*n0;t=0;dt=1e-4;pk=n0;tc=cut;Eb=0;Pt0=443e3*P;Pc0=224.5e3*P
    while t<T:
        n=w/w0
        if trip and tc is None and n>=trip:tc=t+delay
        pt=Pt0*(1-.6*(n-1))
        if tc is not None and t>tc:pt*=exp(-(t-tc)/tau)
        elif chop is not None and t>chop:pt=Pt0*(.55+.45*exp(-(t-chop)/tau))
        load=0
        if brake and t>brake[0]:
            # chopper holds speed at or below 100.5 %
            if n>1.0 or t-brake[0]<.02:load=brake[1];
        p=pt-Pc0*n**2.6-3.0e3*P-load;w+=p/(Jj*w)*dt;t+=dt;pk=max(pk,w/w0);Eb+=load*dt
        if w<.97*w0:break
    return pk,Eb,tc
def protect(k):
    g=k/200;o={};o['start']=start(k);o['start_cold_oil']=start(k,ff=5.);o['start_half_torque']=start(k,Tmax=7.);o['crank_at_15pct']=dict(zip(('Nm','kW'),crank(k,.15)));o['crank_at_20pct']=dict(zip(('Nm','kW'),crank(k,.20)))
    b=(.005,240e3*g);out={}
    for nm,a in dict(brake_then_controller_cut=dict(brake=b,chop=.05),brake_then_shutoff_at_200ms=dict(brake=b,cut=.2),brake_failed_controller_cut_100ms=dict(cut=.1),brake_and_controller_failed_trip_107=dict(trip=1.07,delay=.1),coupling_failed_trip_107=dict(trip=1.07,delay=.1,core_only=True),trip_107_slow_valve_200ms=dict(trip=1.07,delay=.2,core_only=True)).items():
        pk,E,tc=run(k,**a);out[nm]=dict(peak_pct=100*pk,brake_kJ=E/1e3,cut_time_s=tc)
    o['overspeed']=out
    # core shaft parted between impeller and turbine: turbine alone, full gas power held until the cut (conservative)
    s=sqrt(g);Jt=.037*s**5;w0=45000/s*pi/30;Pt=446e3*g
    def alone(tcut=None,trip=None,delay=.1,tau=.08):
        w=w0;t=0;dt=1e-4;pk=1;tc=tcut
        while t<2:
            n=w/w0
            if trip and tc is None and n>=trip:tc=t+delay
            p=Pt*(1-.6*(n-1))*(exp(-(t-tc)/tau) if tc is not None and t>tc else 1);w+=p/(Jt*w)*dt;t+=dt
        return 100*w/w0
    Jf=(.0465-.037+.0062)*s**5;tm=.03*w0/((443e3*g)/(Jf*w0)+Pt/(Jt*w0));o['shaft_break']=dict(ms_to_3pct_difference=tm*1e3,peak_pct_cut_on_difference=alone(tcut=tm+.1),peak_pct_trip_107_only=alone(trip=1.07))
    o['magnet_line_voltage_peak_V']={n:(432 if k==200 else 863)*n/120 for n in(100,110,120)}
    o['brake_ohm']=(400 if k==200 else 800)**2/(240e3*g)
    # bleed valve: 8 % of sea level ISA flow at 60 % of full compressor pressure ratio region and at full pressure
    r=point(k,0,0);m=.08*float(r['air_kg_s']);P,T=float(r['P3_kPa'])*1e3,float(r['T3_K']);A=m*sqrt(T)/(.0404*P*.75);o['handling_bleed']=dict(flow_kg_s=m,bore_mm=sqrt(4*A/pi)*1e3,air_C=T-273.15)
    m=.015*float(r['air_kg_s']);A=m*sqrt(T)/(.0404*P*.75);o['anti_ice']=dict(flow_kg_s=m,bore_mm=sqrt(4*A/pi)*1e3,heat_kW=m*1006*(T-278)/1e3)
    from oil import SEAL_IN,SEAL_OUT;m=4*(SEAL_IN+SEAL_OUT)*g;A=m*sqrt(T)/(.0404*P*.75);o['buffer_air']=dict(flow_kg_s=m,share_pct=100*m/float(r['air_kg_s']),orifice_mm=sqrt(4*A/pi)*1e3)
    return o
if __name__=='__main__':
    import json
    for k in(200,400):print(k,json.dumps(protect(k),indent=1,default=float))
