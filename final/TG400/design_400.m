function [MWS,D]=design_400(candidate,MWS)
% Design-point map scaling using the installed NASA T-MATS gas properties.
if nargin<2
MWS=TurboGenerator_Dyn_setup_everything();
MWS=concept_maps_400(MWS);
end
D=struct('N_rpm',50000,'turbine_W',400000,'compressor_W',200000, ...
 'electrical_W',150000,'PRc',4,'etaC',.79,'etaT',.85,'etaBurner',.99, ...
 'Pa_psia',14.696,'T2_R',518.67,'exhaust_Pt_over_Pa',1.04, ...
 'Jrotor_kgm2',.06,'Jmachine_kgm2',.02,'T4_limit_K',1350, ...
 'parasitic_N2_W',250,'parasitic_N3_W',750);
D.operating_N_rpm=49000; % candidate operating derating, not a change to the sizing point
D.compressor_hard_limit_W=200000;
D.rating_basis='400/200 kW sizing at 50000 rpm; 150 kW DC candidate at 49000 rpm, ISA sea level';
if nargin
 names=fieldnames(candidate);
 for k=1:numel(names)
  assert(isfield(D,names{k}),'Unknown sizing parameter');
  D.(names{k})=candidate.(names{k});
 end
end
MWS.Inlet.eRambase=1;MWS.Burner.dP=.04;MWS.Duct.dP=.01;
D.P2=D.Pa_psia;D.P3=D.P2*D.PRc;D.P4=D.P3*(1-MWS.Burner.dP);
D.P5=D.Pa_psia*D.exhaust_Pt_over_Pa/(1-MWS.Duct.dP);D.PRt=D.P4/D.P5;
h2=TMATS.t2h(D.T2_R,0);s2=TMATS.pt2s(D.P2,D.T2_R,0);
h3=h2+(TMATS.t2h(benchmark_sp2t(s2,D.P3,0),0)-h2)/D.etaC;
D.T3_R=revb_h2t(h3,0);D.Wair_lbm_s=D.compressor_W/(1.414853*745.6998715822702*(h3-h2));
bracket=[.005 .2];if nargin,bracket=D.Wair_lbm_s*[.001 .04];end
D.fuel_lbm_s=fzero(@(f) turbine_power(f,D,h3,MWS.Burner.LHV)-D.turbine_W,bracket);
[~,D.T4_R,D.T5_R]=turbine_power(D.fuel_lbm_s,D,h3,MWS.Burner.LHV);
D.FAR=D.fuel_lbm_s/D.Wair_lbm_s;D.Wgas=D.Wair_lbm_s+D.fuel_lbm_s;
% Preliminary wheel sizing: assumptions exposed, not a blade/stress design.
% No prewhirl, radial compressor exit, selected slip 0.85; turbine U/C0=0.70.
D.geometry.slip_assumed=.85;D.geometry.turbine_U_C0_assumed=.70;
D.geometry.compressor_work_J_kg=D.compressor_W/(D.Wair_lbm_s*.45359237);
D.geometry.turbine_isentropic_work_J_kg=D.turbine_W/(D.Wgas*.45359237*D.etaT);
D.geometry.compressor_U_m_s=sqrt(D.geometry.compressor_work_J_kg/.85);
D.geometry.turbine_U_m_s=.70*sqrt(2*D.geometry.turbine_isentropic_work_J_kg);
D.geometry.compressor_D_m=60*D.geometry.compressor_U_m_s/(pi*D.N_rpm);
D.geometry.turbine_D_m=60*D.geometry.turbine_U_m_s/(pi*D.N_rpm);
D.geometry.compressor_isentropic_loading=D.etaC*D.geometry.compressor_work_J_kg/D.geometry.compressor_U_m_s^2;
D.geometry.turbine_actual_loading=D.turbine_W/(D.Wgas*.45359237)/D.geometry.turbine_U_m_s^2;
D.geometry.status='Preliminary similarity sizing only: blade heights, velocity triangles, clearance and stress unresolved';
% Choose interior map coordinates. These remain surrogate maps, not hardware data.
D.C_NcMap=1;D.C_Rline=2;D.T_NcMap=65;D.T_PRMap=5;
c=MWS.HPC;t=MWS.HPT;
MWS.HPC.s_Nc=D.N_rpm/sqrt(D.T2_R/518.67)/D.C_NcMap;
MWS.HPC.s_Wc=(D.Wair_lbm_s*sqrt(D.T2_R/518.67)/(D.P2/14.695951))/interp2(c.RlineVec,c.NcVec,c.WcArray,D.C_Rline,D.C_NcMap);
MWS.HPC.s_PR=(D.PRc-1)/(interp2(c.RlineVec,c.NcVec,c.PRArray,D.C_Rline,D.C_NcMap)-1);
MWS.HPC.s_eff=D.etaC/interp2(c.RlineVec,c.NcVec,c.EffArray,D.C_Rline,D.C_NcMap);
MWS.HPT.s_Nc=D.N_rpm/sqrt(D.T4_R/518.67)/D.T_NcMap;
MWS.HPT.s_Wc=(D.Wgas*sqrt(D.T4_R/518.67)/(D.P4/14.695951))/interp2(t.PRVec,t.NcVec,t.WcArray,D.T_PRMap,D.T_NcMap);
MWS.HPT.s_PR=(D.PRt-1)/(D.T_PRMap-1);
MWS.HPT.s_eff=D.etaT/interp2(t.PRVec,t.NcVec,t.EffArray,D.T_PRMap,D.T_NcMap);
assert(max(MWS.HPC.EffArray(:)*MWS.HPC.s_eff)<=.80+eps);
assert(max(MWS.HPT.EffArray(:)*MWS.HPT.s_eff)<=.85+eps);
% Unchoked exhaust area, using the same property functions/constants as Nozzle.
P6=D.P5*(1-MWS.Duct.dP);T6=D.T5_R;
Ts=benchmark_sp2t(TMATS.pt2s(P6,T6,D.FAR),D.Pa_psia,D.FAR);
R=interp1(MWS.Noz.FARVec,MWS.Noz.RArray,D.FAR);
rho=D.Pa_psia*144/(R*Ts*778.169233);
v=sqrt(2*(TMATS.t2h(T6,D.FAR)-TMATS.t2h(Ts,D.FAR))*32.174049*778.169233);
MWS.Noz.ATh=D.Wgas*144/(rho*v);D.exhaust_area_m2=MWS.Noz.ATh*.00064516;
MWS.Shaft.N_I=(D.Jrotor_kgm2+D.Jmachine_kgm2)/1.3558179483314;
MWS.Solve.NR_IC=[D.Wair_lbm_s;D.C_Rline;D.PRt];
MWS.Solve.NR_dx=.2;MWS.Solve.N_IC=D.N_rpm;
% The exhaust is intentionally unchoked with small backpressure. Legacy 5%
% PR perturbations cross atmospheric pressure; use local 0.01% differences.
% Smaller perturbations and frequent Jacobian refresh resolve crossings of
% piecewise-linear map cells without relaxing the 1e-9 flow residual target.
MWS.Solve.J_Calc_Per=[.000001 .000001 .000001;-.000001 -.000001 -.000001];
MWS.Solve.NR_Jac_Re=5;
end
function [P,T4,T5]=turbine_power(f,D,h3,LHV)
F=f/D.Wair_lbm_s;W=D.Wair_lbm_s+f;
h4=(D.Wair_lbm_s*h3+f*LHV*D.etaBurner)/W;T4=revb_h2t(h4,F);
h5s=TMATS.t2h(benchmark_sp2t(TMATS.pt2s(D.P4,T4,F),D.P5,F),F);
h5=h4-D.etaT*(h4-h5s);T5=revb_h2t(h5,F);
P=W*(h4-h5)*1.414853*745.6998715822702;
end



