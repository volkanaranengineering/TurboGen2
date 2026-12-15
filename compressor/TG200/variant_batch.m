function variant_batch()
try
 TurboGenerator_Dyn_setup_everything();
 b=load('final_design.mat');p=b.EP;rows=[];
 for delta=0:3
  M=b.MWS;a=readtable(sprintf('variant%d.csv',delta));
  M.HPC.EffArray=reshape(a.eta,21,12)';
  M.HPC.PRArray=reshape(a.PR,21,12)';
  for alt=0:5000:20000
   for dt=[-20 0 20]
    d=b.D;
    d.T2_R=interp1(0:5000:20000,[518.67 500.84 483.03 465.22 447.41],alt)+dt*1.8;
    d.P2=interp1(0:5000:20000,[14.696 12.228 10.108 8.297 6.759],alt);d.Pa_psia=d.P2;
    N=d.N_rpm*max(.9,(d.sea_nc+(1-d.sea_nc)*alt/20000)*sqrt(d.T2_R/b.D.T2_R));
    [~,gen,~]=trim_electric(N,d.electrical_W,p);
    [c,err]=match_search(M,d,N,gen.shaft_W+shaft_loss_400(N,d));
    rows(end+1,:)=[delta alt dt c.T4_K c.etaC c.PRc c.Rline c.fuel_lbm_s*.45359237*3600 c.PRt err err<1e-7&&c.map_inside&&c.T4_K<1350];
   end
  end
 end
 t=array2table(rows,'VariableNames',{'variant','ft','delta_C','T4_K','etaC','PRc','Rline','fuel_kg_h','PRt','err','valid'});
 writetable(t,'sensitivity.csv');disp(t([2 15 17 30 32 45],:));
catch err,disp(getReport(err,'extended'));exit(1);end
exit(0);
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



