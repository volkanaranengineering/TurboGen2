function [T,g,r]=trim_electric(N,P,p)
T=fzero(@(t) dc(t,N,p)-P-p.Rline_ohm*(P/p.Vref)^2,[0 p.rated_Nm]);
g=tg400_generator(N,T,p);r=tg400_rectifier(g,p);
assert(g.map_inside && r.map_inside && g.Iline_rms<=p.Iac_max_A && g.shaft_W<=p.rated_W && p.Ke_LLpeak_V_rpm*N<=p.modulation_limit*p.Vref);
end
function y=dc(t,N,p)
r=tg400_rectifier(tg400_generator(N,t,p),p);y=r.dc_W;
end
