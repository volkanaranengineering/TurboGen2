function install_map(k)
root=fullfile('..','..','final',sprintf('TG%d',k));
load(fullfile(root,'final_design.mat'),'MWS','D','EM','EP');
MWS.top_level=pwd;
A=readtable('compressor.csv');C=MWS.HPC;
C.NcVec=unique(A.speed)';C.RlineVec=unique(A.Rline)';
shape=[numel(C.RlineVec) numel(C.NcVec)];
C.WcArray=reshape(A.Wc,shape)'/.45359237;
C.PRArray=reshape(A.PR,shape)';C.EffArray=reshape(A.eta,shape)';
C.s_Wc=1;C.s_PR=1;C.s_eff=1;C.s_Nc=A.Nref(1);
% Only the normalised speed interval [0.84,1.06] is a calculated boundary.
% Linearly continue for the unused constant-flow diagnostic, never for validation.
B=readtable('peaks.csv');B=B(B.speed<=1.06,:);
C.WcMapSurge=[B.Wc' max(A.Wc)*1.05]/.45359237;
C.PRMapSurge=interp1(B.Wc,B.PR,C.WcMapSurge*.45359237,'linear','extrap');
MWS.HPC=C;
ref=readtable('reference.csv');a=readtable('map.csv');rows=readtable('rows.csv');
MWS.HPT.PRVec=unique(a.ratio)';MWS.HPT.NcVec=unique(a.speed)';
sz=[numel(MWS.HPT.PRVec) numel(MWS.HPT.NcVec)];
MWS.HPT.WcArray=reshape(a.Wcorr_kg_s,sz)'/.45359237;
MWS.HPT.EffArray=reshape(a.eta,sz)';
MWS.HPT.s_Nc=ref.nc;MWS.HPT.s_PR=1;MWS.HPT.s_Wc=1;MWS.HPT.s_eff=1;
D.cooling=ref.bleed;D.maxTip=max(rows.tip_mm)*pi*D.N_rpm/60000;
D.T_NcMap=1;D.T_PRMap=ref.PR;
% Hold the previous staged inertia fixed to isolate map effects.
ii=readtable('../../mechanical/inertia.csv');
idx=ii.kW==k & strcmp(ii.layout,'B') & strcmp(ii.revision,'final');
D.Jrotor_kgm2=ii.annulus_kgm2(idx & strcmp(ii.rotor,'core'));
D.Jmachine_kgm2=ii.annulus_kgm2(idx & strcmp(ii.rotor,'PMA'));
EP.Jmachine_kgm2=D.Jmachine_kgm2;
MWS.Shaft.N_I=(D.Jrotor_kgm2+D.Jmachine_kgm2)/1.3558179483314;
save('final_design.mat','MWS','EM','D','EP');
end
