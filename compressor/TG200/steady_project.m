function steady_project()
TurboGenerator_Dyn_setup_everything();
b=load('final_design.mat');MWS=b.MWS;states=[];
% Same breakpoints as the T-MATS ambient block. Static inlet, zero Mach.
for i=1:5
 for dt=[-20 0 20]
  loads=1;if (i==1 && dt==0)||(i==5 && dt==20),loads=[1 .75 .5];end
  for f=loads
   D=b.D;EP=b.EP;EM=b.EM;alt=5000*(i-1);
   temp=[518.67 500.84 483.03 465.22 447.41];press=[14.696 12.228 10.108 8.297 6.759];
   D.delta_R=dt*1.8;D.T2_R=temp(i)+D.delta_R;D.Pa_psia=press(i);D.P2=D.Pa_psia;
   N=D.N_rpm*max(.90,(D.sea_nc+(1-D.sea_nc)*alt/20000)*sqrt(D.T2_R/b.D.T2_R));
   P=f*D.electrical_W;[T,g,r]=trim_electric(N,P,EP);
   net=g.shaft_W+shaft_loss_400(N,D);
   [c,err]=balance(MWS,D,N,net);
   fuel=c.fuel_lbm_s*.45359237*3600;
   eff=100*P/(c.fuel_lbm_s*MWS.Burner.LHV*1.414853*EM.hp_W);
   wc=c.air_lbm_s*sqrt(D.T2_R/518.67)/(D.P2/14.695951);
   ws=interp1(MWS.HPC.NcVec,MWS.HPC.WcArray(:,1),c.C_NcMap)*MWS.HPC.s_Wc;
   ps=1+(interp1(MWS.HPC.NcVec,MWS.HPC.PRArray(:,1),c.C_NcMap)-1)*MWS.HPC.s_PR;
   margin=100*(wc/ws*ps/c.PRc-1);
   EP.rated_initial_state=[T;EP.Vref;0;EP.Tcool_K+g.loss_W*EP.Rth_gen_K_W;EP.Tcool_K+r.loss_W*EP.Rth_rect_K_W];
   [y,dx]=tg400_core(N,P,EP.rated_initial_state,EP);
   ok=c.map_inside && err<1e-7 && norm(dx,Inf)<1e-5 && ~y(27) && c.T4_K<1350 && c.exhaust_Pt_psia>D.P2;
   states(end+1,:)=[alt dt f D.T2_R/1.8 D.P2*6.894757293 N P/1000 g.shaft_W/1000 c.compressor_W/1000 ...
     c.turbine_W/1000 c.air_lbm_s*.45359237 c.PRc c.T3_K c.T4_K c.T5_K fuel eff fuel*1000/(P/1000) ...
     c.etaT c.mixed_K c.PRt margin c.Rline c.C_NcMap c.T_NcMap c.T_PRMap err ok T g.Iline_rms];
   fprintf('%d %+d %.2f T4 %.1f res %.2g ok %d\n',alt,dt,f,c.T4_K,err,ok);
   if f==1
    MWS.Solve.NR_IC=[c.air_lbm_s;c.Rline;c.PRt];MWS.Solve.N_IC=N;
    MWS.in.Ndmd(:)=N;MWS.in.Alt(:)=alt;EM.fuel_initial=c.fuel_lbm_s;
    D.compressor_W=c.compressor_W;D.turbine_W=c.turbine_W;
    name='sea_trim.mat';if dt==20,name='seahot_trim.mat';elseif dt==-20,name='seacold_trim.mat';end;if i==5,name='cold_trim.mat';end
    name=sprintf('trim_%d_%d.mat',alt,dt);save(name,'MWS','EM','EP','D','c');
    if alt==20000 && dt==20,save('final_design.mat','MWS','EM','EP','D','c');end
   end
  end
 end
end
t=array2table(states,'VariableNames',{'ft','delta_C','load_frac','inlet_K','kPa','rpm','DC_kW','shaft_kW','Pc_kW','Pt_kW','air_kg_s','PR','T3_K','T4_K','T5_K','fuel_kg_h','eff_pct','SFC_g_kWh','etaT','mixed_K','PRt','proxy_margin_pct','Rline','C_Nc','T_Nc','T_PR','residual','valid','torque_Nm','line_A'});
writetable(t,'steady.csv');assert(all(t.valid),'Unresolved steady operating points');
end

function [c,err]=balance(M,D,N,net)
% Solve for map line, exhaust pressure above ambient and normalized fuel.
opt=optimset('Display','off','TolX',1e-10,'TolFun',1e-20,'MaxFunEvals',1700);
z=fminsearch(@cost,[2 .6 1],opt);
[e,c]=point(z);err=norm(e,Inf);
 function v=cost(u)
  if u(1)<1||u(1)>3||u(2)<.01||u(2)>6||u(3)<.05||u(3)>4
   v=100+sum(u.^2);return
  end
  e=point(u);v=sum(e.^2);
 end
 function [e,c]=point(u)
  nc=N/sqrt(D.T2_R/518.67)/M.HPC.s_Nc;
  pr=1+(interp2(M.HPC.RlineVec,M.HPC.NcVec,M.HPC.PRArray,u(1),nc)-1)*M.HPC.s_PR;
  pt=pr*(1-M.Burner.dP)*(1-M.Duct.dP)/(1+.04*u(2));
  [e,c]=cycle_400([u(1) pt u(3)*D.fuel_lbm_s],N,M,D,net);
 end
end


