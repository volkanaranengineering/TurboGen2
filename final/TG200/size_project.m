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
[MWS,D]=search_design(a,net,EP,template,kW);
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

