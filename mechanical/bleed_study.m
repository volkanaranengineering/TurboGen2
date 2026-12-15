function bleed_study
% Run from mechanical in MATLAB. Fixed original maps with unrecovered service bleed.
root=fileparts(mfilename('fullpath'));old=pwd;cl=onCleanup(@()cd(old));rows=[];
for k=[200 400]
 cd(fullfile(root,'..','final',sprintf('TG%d',k)));
 TurboGenerator_Dyn_setup_everything();
 for point={'sea_trim.mat','final_design.mat'}
  b=load(point{1});N=b.MWS.Solve.N_IC;d=b.D;
  [~,g,~]=trim_electric(N,k*1000,b.EP);
  demand=g.shaft_W+shaft_loss_400(N,d);
  for loss=[0 .02]
   m=b.MWS;m.HPT.s_eff=m.HPT.s_eff*(.85-loss)/.85;
   for bleed=[0 .02 .04 .06 .08]
    d.service_bleed_fraction=bleed;
    [c,e]=balance(m,d,N,demand);
    ok=c.map_inside && e<1e-7 && c.exhaust_Pt_psia>d.P2 && c.fuel_lbm_s<=b.EM.fuel_max;
    rows(end+1,:)=[k b.MWS.in.Alt(1) loss bleed c.T4_K c.T3_K c.fuel_lbm_s*.45359237*3600 ...
      c.turbine_W/1000 c.compressor_W/1000 c.air_lbm_s*bleed*.45359237 e ok ok&&c.T4_K<=1350];
   end
  end
 end
end
t=array2table(rows,'VariableNames',{'kW','ft','etaT_drop','bleed','T4_K','T3_K','fuel_kg_h','Pt_kW','Pc_kW','bleed_kg_s','residual','matched','within_T4'});
writetable(t,fullfile(root,'bleed.csv'));disp(t);fprintf('BLEED_COMPLETE\n');
end

function [c,err]=balance(M,D,N,net)
% Solve for map line, exhaust pressure above ambient and normalized fuel.
opt=optimset('Display','off','TolX',1e-10,'TolFun',1e-20,'MaxFunEvals',1700);
z=fminsearch(@cost,[2 1 1],opt);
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



