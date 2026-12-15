function build_nozzle_benchmark()
root=fileparts(mfilename('fullpath'));old=pwd;restore=onCleanup(@()cd(old));
cd(fullfile(root,'native_nozzle'));
mex('-outdir',root,'Nozzle_Benchmark.c','Nozzle_TMATS_body.c','PcalcStat_TMATS.c', ...
 'pt2sc_TMATS.c','sp2tc_TMATS.c','t2hc_TMATS.c','interp1Ac_TMATS.c', ...
 'interp2Ac_TMATS.c','functions_TMATS.c');
fprintf('LOCAL_NOZZLE_BUILD_PASS\n');
end
