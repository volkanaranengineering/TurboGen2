function run_duty(kW,point,step)
if nargin<2,point='hot';end
if nargin<3,step=.0025;end
load('final_design.mat','MWS','EM','EP','D');
if ~strcmp(point,'hot'),load(['trim_' point '.mat'],'MWS','EM','EP','D');end
MWS.Solve.T=step;
m=sprintf('TG%d_Refined',kW);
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
cool=raw.s2.W.Data(:)-raw.s3.W.Data(:);
checks.cooling=max(abs(cool./raw.s2.W.Data(:)-D.cooling))<1e-7;
checks.returned=max(abs(raw.s5.W.Data(:)-raw.s4.W.Data(:)-cool))<1e-7;
disp(checks);
writetable(table(raw.TG_speed.Time(:),cool*.45359237,raw.s3.Tt.Data(:)/1.8,raw.s4.W.Data(:)*.45359237,raw.s5.W.Data(:)*.45359237,raw.s5.Tt.Data(:)/1.8,'VariableNames',{'time_s','cooling_kg_s','T3_K','W4_kg_s','W5_kg_s','T5_K'}),fullfile(out,'cooling.csv'));
fid=fopen(fullfile(out,'checks.json'),'w');fwrite(fid,jsonencode(checks));fclose(fid);
fprintf('FINISHED %d %s %g\n',kW,point,step);
end

