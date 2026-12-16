function [e,c]=cycle_400(x,N,M,D,loadW)
% Independent steady cycle used to initialize the native Simulink model.
% x=[Rline, turbine expansion ratio, fuel lbm/s]. No map extrapolation in accepted solutions.
r=x(1);pr=x(2);f=x(3);theta=D.T2_R/518.67;nc=N/sqrt(theta)/M.HPC.s_Nc;
map=@(a) interp2(M.HPC.RlineVec,M.HPC.NcVec,a,min(max(r,1),3),nc);
W=map(M.HPC.WcArray)*M.HPC.s_Wc*(D.P2/14.695951)/sqrt(theta);
pc=1+(map(M.HPC.PRArray)-1)*M.HPC.s_PR;ec=map(M.HPC.EffArray)*M.HPC.s_eff;
h2=TMATS.t2h(D.T2_R,0);p3=D.P2*pc;
h3=h2+(TMATS.t2h(benchmark_sp2t(TMATS.pt2s(D.P2,D.T2_R,0),p3,0),0)-h2)/ec;
bleed=D.cooling;
wb=W*(1-bleed);F=f/wb;wg=wb+f;h4=(wb*h3+f*M.Burner.LHV*D.etaBurner)/wg;T4=revb_h2t(h4,F);
% Bleed bypasses burner. Native turbine mixes before work with map efficiency based on all returned mass.
wg=W+f;F=f/W;h4=(W*h3+f*M.Burner.LHV*D.etaBurner)/wg;Tm=revb_h2t(h4,F);
p4=p3*(1-M.Burner.dP);p5=p4/max(pr,1.01);tn=N/sqrt(T4/518.67)/M.HPT.s_Nc;tp=1+(pr-1)/M.HPT.s_PR;
tm=@(a) interp2(M.HPT.PRVec,M.HPT.NcVec,a,min(max(tp,min(M.HPT.PRVec)),max(M.HPT.PRVec)),min(max(tn,min(M.HPT.NcVec)),max(M.HPT.NcVec)));
et=tm(M.HPT.EffArray)*M.HPT.s_eff;
h5=h4-et*(h4-TMATS.t2h(benchmark_sp2t(TMATS.pt2s(p4,Tm,F),p5,F),F));T5=revb_h2t(h5,F);
p6=p5*(1-M.Duct.dP);Ts=benchmark_sp2t(TMATS.pt2s(max(p6,D.Pa_psia),T5,F),D.Pa_psia,F);
R=interp1(M.Noz.FARVec,M.Noz.RArray,F);rho=D.Pa_psia*144/(R*Ts*778.169233);
v=sqrt(max(0,2*(h5-TMATS.t2h(Ts,F))*32.174049*778.169233));wn=M.Noz.ATh*rho*v/144;
Pt=wg*(h4-h5)*1.414853*745.6998715822702;Pc=W*(h3-h2)*1.414853*745.6998715822702;
e=[(wg*sqrt(T4/518.67)/(p4/14.695951)-tm(M.HPT.WcArray)*M.HPT.s_Wc);(wg-wn);(Pt-Pc-loadW)/200000];
c=struct('air_lbm_s',W,'fuel_lbm_s',f,'Rline',r,'PRt',pr,'turbine_W',Pt,'compressor_W',Pc,'T4_K',T4/1.8,'T5_K',T5/1.8,'PRc',pc,'T_NcMap',tn,'T_PRMap',tp,'exhaust_Pt_psia',p6);
c.mixed_K=Tm/1.8;c.T3_K=revb_h2t(h3,0)/1.8;c.C_NcMap=nc;c.etaC=ec;c.etaT=et;c.FAR=F;
c.map_inside=r>=1&&r<=3&&nc>=min(M.HPC.NcVec)&&nc<=max(M.HPC.NcVec)&&tn>=min(M.HPT.NcVec)&&tn<=max(M.HPT.NcVec)&&tp>=min(M.HPT.PRVec)&&tp<=max(M.HPT.PRVec);
end
