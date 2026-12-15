try
k=str2double(regexp(pwd,'\d+$','match','once'));
size_project(k);
steady_project;
for test={'sea','hot','cold','seahot','seacold'}
 run_duty(k,test{1});
end
run_duty(k,'hot',.00125);
run_duty(k,'sea',.00125);
disp('OPT_COMPLETE');
catch err,disp(getReport(err,'extended'));exit(1);end
exit(0);

