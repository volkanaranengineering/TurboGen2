function build_properties_revb()
root=fileparts(mfilename('fullpath'));old=pwd;cleanup=onCleanup(@()cd(old));cd(fullfile(root,'native_nozzle'));
common={'pt2sc_TMATS.c','sp2tc_TMATS.c','t2hc_TMATS.c','h2tc_TMATS.c','interp1Ac_TMATS.c','interp2Ac_TMATS.c','interp3Ac_TMATS.c','functions_TMATS.c'};
for part={'Compressor','Turbine','Burner'}
 mex('-outdir',root,[part{1} '_RevB.c'],[part{1} '_TMATS_body.c'],common{:});
end
mex('-outdir',root,'revb_h2t.c','h2tc_TMATS.c');
mex('-outdir',root,'benchmark_sp2t.c','sp2tc_TMATS.c');
fprintf('REVB_LOCAL_PROPERTY_BUILDS_PASS\n');
end
