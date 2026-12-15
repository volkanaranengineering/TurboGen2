function [y,dx]=tg400_core(N,Pdemand,x,p)
% States: extraction torque, bus voltage, PI integral power, gen/rect temp K.
% Positive powers follow shaft -> AC -> DC -> cable -> bus -> load.
Tstate=x(1);V=x(2);z=x(3);Tg=x(4);Tr=x(5);
assert(V>0&&isfinite(V),'DC bus collapsed; trajectory is invalid.');
omega=max(N*2*pi/60,1);
assert(isfinite(N)&&N>0&&all(isfinite(x))&&isfinite(Pdemand),'TG400:InvalidState','Invalid speed, demand or electrical state.');
Tmax=min(p.rated_Nm,p.rated_W/omega);T=min(max(Tstate,0),Tmax);
voltage_feasible=p.Ke_LLpeak_V_rpm*N<=p.modulation_limit*V;
if ~voltage_feasible,T=0;end
g=tg400_generator(N,T,p);r=tg400_rectifier(g,p);c=tg400_cable(r.dc_W,V,p.Rline_ohm);
% Ideal fast inner current loop. Command saturation alone cannot enforce the
% actual current during a bus sag because extraction torque has a finite lag.
current_limited=c.I_A>p.Igen_max_A||g.Iline_rms>p.Iac_max_A;
if current_limited
 lo=0;hi=T;
 for k=1:36
  mid=(lo+hi)/2;gm=tg400_generator(N,mid,p);rm=tg400_rectifier(gm,p);
  cm=tg400_cable(rm.dc_W,V,p.Rline_ohm);
  if cm.I_A>p.Igen_max_A||gm.Iline_rms>p.Iac_max_A,hi=mid;else,lo=mid;end
 end
 T=lo;g=tg400_generator(N,T,p);r=tg400_rectifier(g,p);c=tg400_cable(r.dc_W,V,p.Rline_ohm);
end
% Current-limited constant-power sink. Below Vfloor use a linear current falloff.
Pload_request=min(max(Pdemand,0),p.electrical_rated_W);
Iload=min(Pload_request/max(V,p.Vfloor),p.Iload_max_A)*min(1,V/p.Vfloor);
if V<p.load_disconnect_V,Iload=0;end
Pload=V*Iload;
feedforward=Pload+p.Rline_ohm*Iload^2;
error=p.Vref-V;Praw=feedforward+p.Kp_W_V*error+z;
Pmax=min(Tmax*omega*g.eta*r.eta,p.Igen_max_A*V+p.Rline_ohm*p.Igen_max_A^2);
Pmax=min(Pmax,3*g.Vphase_rms*p.power_factor*p.Iac_max_A*r.eta);
if ~voltage_feasible,Pmax=0;end
Plimited=min(max(Praw,0),Pmax);
Tcmd=Plimited/max(g.eta*r.eta*omega,1);
Tdot=min(max((Tcmd-Tstate)/p.torque_tau_s,-p.torque_rate_Nm_s),p.torque_rate_Nm_s);
duty=min(max((V-p.brake_on_V)/(p.brake_full_V-p.brake_on_V),0),1);
Pbrake=duty*V^2/p.brake_R_ohm;
Vdot=(c.I_A-Iload-Pbrake/V)/p.Cbus_F;
zdot=p.Ki_W_Vs*error+p.Kaw_per_s*(Plimited-Praw);
Qcool_g=(Tg-p.Tcool_K)/p.Rth_gen_K_W;Qcool_r=(Tr-p.Tcool_K)/p.Rth_rect_K_W;
Tgdot=(g.loss_W-Qcool_g)/p.Cgen_J_K;Trdot=(r.loss_W-Qcool_r)/p.Crect_J_K;
dx=[Tdot;Vdot;zdot;Tgdot;Trdot];
% Stable public vector layout declared in tg400_signals.m.
y=[g.shaft_W/p.hp_W;Pload;g.shaft_W;Pdemand;V;c.I_A;Iload;T;g.ac_W;r.dc_W; ...
 g.loss_W;r.loss_W;c.loss_W;c.Vsource_V;g.eta;r.eta;Tg;Tr;Vdot;Tgdot;Trdot; ...
 Qcool_g;Qcool_r;Tcmd;double(g.map_inside);double(r.map_inside); ...
 double(abs(Praw-Plimited)>1e-6||current_limited||~voltage_feasible);g.Iline_rms;g.Vphase_rms;Pbrake;double(voltage_feasible);double(~voltage_feasible)];
end
