function matched_batch()
try
 k=str2double(regexp(pwd,'\d+$','match','once'));
 install_map(k);
 steady_project;
 verify_envelope;
 run_duty(k,'hot');
 run_duty(k,'0_0');
 run_duty(k,'20000_-20');
 run_duty(k,'0_20');
 run_duty(k,'0_-20');
 run_duty(k,'hot',.00125);
 disp('MATCH_COMPLETE');
catch err,disp(getReport(err,'extended'));exit(1);end
exit(0);
end
