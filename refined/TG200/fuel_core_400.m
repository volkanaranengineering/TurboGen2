function [fuel,dx]=fuel_core_400(request,measured,x,p)
% Tracking anti-windup includes both valve amplitude and rate/lag limitations.
e=request-measured;raw=p.Kp*e+x(1);
cmd=min(max(raw,p.fuel_min),p.fuel_max);
fuel=min(max(x(2),p.fuel_min),p.fuel_max);
dx=[p.Ki*e+p.Kaw*(fuel-raw);min(max((cmd-x(2))/p.fuel_tau_s,-p.fuel_rate_lbm_s2),p.fuel_rate_lbm_s2)];
end
