function size_project(kW)
% Stage 1. Size at the pressure ceiling on the hot day.
assert(ismember(kW,[200 400]) && endsWith(pwd,sprintf('TG%d',kW)));
P=kW*1000;N=45000*sqrt(200/kW);V=2*kW;hp=745.6998715822702;
s=P/150000;n=N/50000;
a=struct('N_rpm',N,'operating_N_rpm',N,'electrical_W',P,'T2_R',483.41,'Pa_psia',6.759, ...
 'parasitic_N2_W',250*s,'parasitic_N3_W',750*s,'Jmachine_kgm2',.02*s/n^2,'Jrotor_kgm2',.06*s/n^2, ...
 'compressor_hard_limit_W',Inf,'rating_basis','20000 ft ISA +20 static, preliminary DC power');
EP=scaled_electrical(a,hp,s,n,V/600);
[T,g,r]=trim_electric(N,P,EP);net=g.shaft_W+shaft_loss_400(N,a);
EP.rated_initial_state=[T;V;0;EP.Tcool_K+g.loss_W*EP.Rth_gen_K_W;EP.Tcool_K+r.loss_W*EP.Rth_rect_K_W];
template=concept_maps_400(TurboGenerator_Dyn_setup_everything());
rows=[];best=Inf;
for pr=[4 5 6]
 for ratio=[.85 .95 1.05 1.15 1.25 1.35]
  a.PRc=pr;a.compressor_W=net*ratio;a.turbine_W=net*(1+ratio);
  [m,d]=design_400(a,template);
  [e,c]=cycle_400([2 d.PRt d.fuel_lbm_s],N,m,d,net);
  assert(norm(e,Inf)<1e-7 && c.map_inside);
  pass=c.T4_K<=1290 && d.geometry.turbine_U_m_s<=700;
  rows(end+1,:)=[pr ratio a.compressor_W/1000 a.turbine_W/1000 c.T4_K d.geometry.turbine_U_m_s ...
   d.Wair_lbm_s*.45359237 d.fuel_lbm_s*.45359237*3600 P/(d.fuel_lbm_s*m.Burner.LHV*1.414853*hp)*100 pass];
  if pass && d.fuel_lbm_s<best
   best=d.fuel_lbm_s;MWS=m;D=d;winner=size(rows,1);
  end
 end
end
assert(isfinite(best));
grid=array2table(rows,'VariableNames',{'PR','split','Pc_kW','Pt_kW','T4_K','U_m_s','air_kg_s','fuel_kg_h','eff_pct','eligible'});
grid.selected=(1:height(grid))'==winner;writetable(grid,'trade.csv');disp(grid);
D.delta_R=36;
MWS.Solve.T=.0025;MWS.in.SimTime=10;MWS.in.t_vec=[0 1 4 10];
MWS.in.Ndmd=N*ones(1,4);MWS.in.Alt=20000*ones(1,4);
EM=struct('hp_W',hp,'preparation_s',0,'fuel_initial',D.fuel_lbm_s,'dyno_W',0, ...
 'fuel_min',.3*D.fuel_lbm_s,'fuel_max',1.8*D.fuel_lbm_s,'fuel_tau_s',.03, ...
 'fuel_rate_lbm_s2',.05*s,'Kp',.00002*s/n,'Ki',.00004*s/n,'Kaw',10, ...
 'command',[[0;1;2;3;4;10] P*[1;1;.9;.9;1;1]]);
save('final_design.mat','D','MWS','EP','EM');
fid=fopen('design.json','w');fwrite(fid,jsonencode(struct('D',D,'EP',EP,'EM',EM,'generator',g,'rectifier',r)));fclose(fid);
end
