function run_duty(kW,point,step)
if nargin<2,point='hot';end
if nargin<3,step=.0025;end
load('final_design.mat','MWS','EM','EP','D');
if ~strcmp(point,'hot'),load([point '_trim.mat'],'MWS','EM','EP','D');end
MWS.Solve.T=step;
m=sprintf('TG%d_Altitude',kW);
load_system(m);cl=onCleanup(@() close_system(m,0));
in=Simulink.SimulationInput(m);
in=in.setVariable('MWS',MWS).setVariable('D',D).setVariable('EM',EM).setVariable('EP',EP);
in=in.setModelParameter('ReturnWorkspaceOutputs','on','LimitDataPoints','off');
raw=sim(in);
out=sprintf('%s_%gms',point,step*1000);if ~exist(out,'dir'),mkdir(out);end
q=struct('rpm',MWS.Solve.N_IC,'T4_max_K',1350,'compressor_max_kW',Inf,'turbine_max_kW',Inf);
checks=check_duty(raw,MWS,D,EP,q,out);
checks.atmosphere=max(abs(raw.s2.Tt.Data(:)-D.T2_R))<.01 && max(abs(raw.s2.Pt.Data(:)-D.P2))<.001;
fprintf('Inlet target %.9f R %.9f psia actual %.9f R %.9f psia\n',D.T2_R,D.P2,raw.s2.Tt.Data(1),raw.s2.Pt.Data(1));
disp(checks);
save(fullfile(out,'simulation.mat'),'raw','MWS','EM','EP','D','checks');
fid=fopen(fullfile(out,'checks.json'),'w');fwrite(fid,jsonencode(checks));fclose(fid);
fprintf('FINISHED %d %s %g\n',kW,point,step);
end

