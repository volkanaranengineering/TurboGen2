function verify_envelope()
% Independent rerun on 1,000 ft and 10 C increments with the frozen design.
TurboGenerator_Dyn_setup_everything();
b=load('final_design.mat');p=b.EP;M=b.MWS;
rows=[];
for alt=0:1000:20000
 for dt=-20:10:20
  d=b.D;d.delta_R=1.8*dt;
  d.T2_R=interp1(0:5000:20000,[518.67 500.84 483.03 465.22 447.41],alt)+d.delta_R;
  d.P2=interp1(0:5000:20000,[14.696 12.228 10.108 8.297 6.759],alt);d.Pa_psia=d.P2;
  f=max(.90,(d.sea_nc+(1-d.sea_nc)*alt/20000)*sqrt(d.T2_R/b.D.T2_R));
  N=d.N_rpm*f;P=d.electrical_W;
  [T,g,r]=trim_electric(N,P,p);
  [c,err]=match_search(M,d,N,g.shaft_W+shaft_loss_400(N,d));
  x=[T;p.Vref;0;p.Tcool_K+g.loss_W*p.Rth_gen_K_W;p.Tcool_K+r.loss_W*p.Rth_rect_K_W];
  [y,dx]=tg400_core(N,P,x,p);
  tip=f*d.maxTip;
  pass=err<1e-7 && norm(dx,Inf)<1e-5 && c.map_inside && ~y(27) && y(31) && ...
    c.T4_K<1350 && tip<=700 && abs(y(2)-P)<.01 && c.exhaust_Pt_psia>d.P2;
  rows(end+1,:)=[alt dt N y(2)/1000 c.fuel_lbm_s*.45359237*3600 c.T4_K c.turbine_W/1000 ...
    c.compressor_W/1000 tip g.Iline_rms T c.C_NcMap c.T_NcMap err norm(dx,Inf) c.T3_K c.mixed_K c.PRt c.etaT c.air_lbm_s*.45359237 c.PRc c.T5_K c.Rline c.etaC pass];
 end
end
t=array2table(rows,'VariableNames',{'ft','delta_C','rpm','DC_kW','fuel_kg_h','T4_K','Pt_kW','Pc_kW',...
 'rim_m_s','ac_A','torque_Nm','C_Nc','T_Nc','flow_residual','state_residual','T3_K','mixed_K','PRt','etaT','air_kg_s','PRc','T5_K','Rline','etaC','valid'});
writetable(t,'envelope.csv');
fprintf('Dense grid valid %d of %d, max T4 %.4f K, max rim %.3f m/s\n',sum(t.valid),height(t),max(t.T4_K),max(t.rim_m_s));
assert(all(t.valid));
end

function [c,err]=match_search(M,D,N,net)
% Damped finite-difference Newton iteration. Final verification uses fminsearch.
x=[2;.6;1];
for i=1:12
 [e,c]=point(x);err=norm(e,Inf);if err<1e-9,return;end
 J=zeros(3);h=1e-5;
 for j=1:3
  y=x;y(j)=y(j)+h;J(:,j)=(point(y)-e)/h;
 end
 if rcond(J)<1e-12,return;end
 step=J\e;
 for t=0:8
  y=x-step/2^t;
  if y(1)>1 && y(1)<3 && y(2)>.01 && y(3)>.01 && norm(point(y),Inf)<err,break;end
 end
 if t==8,return;end
 x=y;
end
 function [e,c]=point(z)
  nc=N/sqrt(D.T2_R/518.67)/M.HPC.s_Nc;
  pr=1+(interp2(M.HPC.RlineVec,M.HPC.NcVec,M.HPC.PRArray,z(1),nc)-1)*M.HPC.s_PR;
  pt=pr*(1-M.Burner.dP)*(1-M.Duct.dP)/(1+.04*z(2));
  [e,c]=cycle_400([z(1) pt z(3)*D.fuel_lbm_s],N,M,D,net);
 end
end


