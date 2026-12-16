function checks=check_duty(raw,M,D,p,q,out)
t=raw.TG_speed.Time(:);N=raw.TG_speed.Data(:);h=745.6998715822702;
x=reshape(raw.EP_signals.Data,numel(t),[]);
pc=-raw.TG_compressor_hp.Data(:)*h;pt=raw.TG_turbine_hp.Data(:)*h;
temp=raw.s4.Tt.Data(:)/1.8;flow=max(abs(reshape(raw.TG_errors.Data,numel(t),[])),[],2);
nc=raw.C_Data.NcMap.Data(:);pr=raw.C_Data.PRMap.Data(:);
row=interp1(M.HPC.NcVec,M.HPC.PRArray,nc,'linear',NaN);
tn=raw.T_Data.NcMap.Data(:);tp=raw.T_Data.PRMap.Data(:);
fuel=raw.TG_fuel.Data(:)*.45359237;
wc=raw.s2.W.Data(:)*.45359237.*sqrt(raw.s2.Tt.Data(:)/518.67)./(raw.s2.Pt.Data(:)/14.695951);
trace=table(t,N,x(:,4),x(:,2),x(:,5),pc,pt,temp,fuel,flow,nc,pr,tn,tp,wc, ...
 'VariableNames',{'time_s','rpm','request_W','load_W','bus_V','compressor_W','turbine_W','T4_K','fuel_kg_s','flow_error','C_Nc','C_PR','T_Nc','T_PR','Wc'});
writetable(trace,fullfile(out,'trajectory.csv'));
checks.converged=t(end)>=9.999 && all(all(isfinite([trace{:,:} x]))) && max(flow)<=M.Solve.C_Lim && max(raw.TG_iter.Data(:))<M.Solve.Max_Iter;
checks.maps=all(pr>=min(row,[],2)-1e-8 & pr<=max(row,[],2)+1e-8 & ...
 tn>=min(M.HPT.NcVec)&tn<=max(M.HPT.NcVec)&tp>=min(M.HPT.PRVec)&tp<=max(M.HPT.PRVec)) && all(all(x(:,25:26)==1));
checks.temperature=max(temp)<=q.T4_max_K;
checks.power_caps=max(pc)<=1000*q.compressor_max_kW && max(pt)<=1000*q.turbine_max_kW;
checks.speed=max(abs(N/q.rpm-1))<.05;
checks.bus=max(abs(x(:,5)/p.Vref-1))<.05 && all(x(:,31)==1);
checks.delivery=max(abs(x(:,2)-x(:,4)))<.001*D.electrical_W && abs(min(x(:,2))/D.electrical_W-.9)<.001;
rated=t>=.25 & t<=.95;
checks.rating=any(rated) && max(abs(pc(rated)/D.compressor_W-1))<.005 && ...
 max(abs(pt(rated)/D.turbine_W-1))<.005 && max(abs(x(rated,2)/D.electrical_W-1))<.001;
checks.recovery=abs(N(end)/q.rpm-1)<.005 && abs(x(end,2)/D.electrical_W-1)<.001;
end
