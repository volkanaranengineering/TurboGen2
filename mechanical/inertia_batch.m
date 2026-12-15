function inertia_batch
% One hot-ceiling sensitivity per rating. Keep original gas maps and controls.
try
 root=pwd;tab=readtable('inertia.csv');results=[];
 for k=[200 400]
  cd(fullfile(root,'..','final',sprintf('TG%d',k)));
  TurboGenerator_Dyn_setup_everything();
  b=load('final_design.mat');D=b.D;EM=b.EM;EP=b.EP;MWS=b.MWS;
  rows=tab.kW==k & strcmp(tab.layout,'B') & strcmp(tab.revision,'final');
  D.Jrotor_kgm2=tab.annulus_kgm2(rows & strcmp(tab.rotor,'core'));
  D.Jmachine_kgm2=tab.annulus_kgm2(rows & strcmp(tab.rotor,'PMA'));
  EP.Jmachine_kgm2=D.Jmachine_kgm2;
  MWS.Shaft.N_I=(D.Jrotor_kgm2+D.Jmachine_kgm2)/1.3558179483314;
  m=sprintf('TG%d_Altitude',k);load_system(m);
  in=Simulink.SimulationInput(m);
  in=in.setVariable('MWS',MWS).setVariable('D',D).setVariable('EM',EM).setVariable('EP',EP);
  in=in.setModelParameter('ReturnWorkspaceOutputs','on','LimitDataPoints','off');
  raw=sim(in);
  out=fullfile(root,sprintf('TG%d_inertia',k));if ~exist(out,'dir'),mkdir(out);end
  q=struct('rpm',D.N_rpm,'T4_max_K',1350,'compressor_max_kW',Inf,'turbine_max_kW',Inf);
  checks=check_duty(raw,MWS,D,EP,q,out);
  fid=fopen(fullfile(out,'checks.json'),'w');fwrite(fid,jsonencode(checks));fclose(fid);
  results(end+1,:)=[k MWS.Shaft.N_I*1.3558179483314 max(abs(raw.TG_speed.Data(:)/D.N_rpm-1))*100 max(raw.s4.Tt.Data(:))/1.8 all(cell2mat(struct2cell(checks)))];
  close_system(m,0);cd(root);disp(results)
 end
 writetable(array2table(results,'VariableNames',{'kW','J_kgm2','speed_dev_pct','peak_T4_K','pass'}),'inertia_run.csv');
catch err,disp(getReport(err,'extended'));exit(1);end
exit(0);

end
