function g=tg400_generator(N,T,p)
% Generator-quadrant SI adaptation of EMTAT speed/torque efficiency approach.
g.omega=N*2*pi/60;
g.map_inside=N>=p.gen_N(1)&&N<=p.gen_N(end)&&T>=p.gen_T(1)&&T<=p.gen_T(end);
n=min(max(N,p.gen_N(1)),p.gen_N(end));t=min(max(T,p.gen_T(1)),p.gen_T(end));
g.eta=tg400_map2(p.gen_N,p.gen_T,p.gen_eta,n,t);
g.shaft_W=max(0,T)*max(0,g.omega);g.ac_W=g.eta*g.shaft_W;g.loss_W=g.shaft_W-g.ac_W;
g.Vphase_rms=p.Ke_LLpeak_V_rpm*max(N,0)/sqrt(6);
g.Iline_rms=g.ac_W/max(3*g.Vphase_rms*p.power_factor,1);
end
