function [MWS,D]=search_design(a,net,EP,template,kW)
% Discrete search. Preserve nominal generator and component efficiencies.
folder=fullfile('..','..','baseline',sprintf('TG%d',kW));
ref=readtable(fullfile(folder,'steady.csv'));mass=readtable(fullfile(folder,'sizing.csv'));
baseAir=ref.air_kg_s(end-2);baseFuel=mean(ref.fuel_kg_h(ref.ft==0 & ref.load_frac==1));
baseHot=ref.fuel_kg_h(end-2);base=jsondecode(fileread(fullfile(folder,'design.json')));
rows=[];best=inf;scales=[.86 .88 .90 .92];temps=[482.67 518.67 554.67];
for j=1:numel(scales)
 for l=1:3
  N=a.N_rpm*max(.90,scales(j)*sqrt(temps(l)/483.41));
  [~,g,~]=trim_electric(N,kW*1000,EP);
  demand(j,l)=g.shaft_W+shaft_loss_400(N,a);
 end
end
for pr=5.55:.05:6.20
 fprintf('Searching PR %.2f\n',pr);
 for ratio=round(100*(1+.28*(pr-5.6)))/100+(-.01:.01:.04)
  for back=[1.024 1.026 1.028 1.030]
   a.exhaust_Pt_over_Pa=back;a.PRc=pr;a.compressor_W=net*ratio;a.turbine_W=net*(1+ratio);
   [m,d]=design_400(a,template);
   air=d.Wair_lbm_s*.45359237;hot=d.fuel_lbm_s*.45359237*3600;
   kg=1.15*(mass.core_kg*(air/baseAir)^.8+kW/6);
   area=d.exhaust_area_m2/base.D.exhaust_area_m2;
   u=d.geometry.turbine_U_m_s;T4=d.T4_R/1.8;
   valid=T4<=1290 && u<=697.8 && area<=1.25 && hot<=baseHot && kg<mass.dry_kg;
   for j=1:numel(scales)
    sl=nan(1,3);score=Inf;nc=scales(j);
    if valid
     for l=1:3
      dd=d;dd.Pa_psia=14.696;dd.P2=14.696;dd.T2_R=temps(l);
      N=d.N_rpm*max(.90,nc*sqrt(dd.T2_R/d.T2_R));
      [c,e]=match_search(m,dd,N,demand(j,l));
      if c.map_inside && e<1e-7 && c.T4_K<1290 && u*N/d.N_rpm<=700
       sl(l)=c.fuel_lbm_s*.45359237*3600;
      end
     end
     if all(isfinite(sl))
      score=.50*mean(sl)/baseFuel+.35*kg/mass.dry_kg+.15*hot/baseHot;
     end
    end
    rows(end+1,:)=[pr ratio back nc T4 u area air kg hot sl mean(sl) score];
    if score<best
     winner=size(rows,1);best=score;D=d;MWS=m;D.sea_nc=nc;
    end
    if ~valid,break;end
   end
  end
 end
end
assert(isfinite(best));
grid=array2table(rows,'VariableNames',{'PR','split','back','sea_nc','T4_K','U_m_s','area_ratio','air_kg_s','dry_kg','hot_kg_h','sea_cold','sea_ISA','sea_hot','sea_mean','score'});
grid.selected=(1:height(grid))'==winner;writetable(grid,'trade.csv');disp(grid(winner,:));
end

function [c,err]=match_search(M,D,N,net)
% Damped finite-difference Newton iteration. Final verification uses fminsearch.
x=[2;1;1.25];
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

