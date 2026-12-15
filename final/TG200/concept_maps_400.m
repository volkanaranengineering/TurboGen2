function M=concept_maps_400(M)
% SYNTHETIC conceptual centrifugal-compressor map; not measured hardware data.
% Wc scales with Nc; ISENTROPIC ENTHALPY RISE scales with Nc^2.
% Convert head to PR with T-MATS air properties, not PR-1 proportional to Nc^2.
% Rline describes position between a stipulated surge boundary and choke edge.
n=M.HPC.NcVec(:);anchors=M.HPC.RlineVec;
phi=[.72 .78 .84 .90 .95 1 1.04 1.075 1.10 1.12 1.13];
head=[1.12 1.12 1.10 1.08 1.045 1 .92 .80 .64 .46 .25];
eta=[.65 .70 .75 .785 .80 .80 .79 .76 .71 .64 .53];
% Shape-preserving interpolation removes coarse synthetic-map corners while
% retaining every stipulated anchor, the peak efficiency and both boundaries.
r=1:.02:3;
phi=interp1(anchors,phi,r,'pchip');
head=interp1(anchors,head,r,'pchip');
eta=interp1(anchors,eta,r,'pchip');
M.HPC.RlineVec=r;
M.HPC.WcArray=206*(n*phi);
M.HPC.PRArray=head_to_map(n.^2*head);
M.HPC.EffArray=(1-.2*(1-n).^2)*eta;
% Native SMW diagnostic asks for surge pressure at the OPERATING flow. Supply
% the analytic boundary over that lookup domain (not extra operating speed maps).
ns=.4:.025:1.7;
M.HPC.WcMapSurge=206*ns*phi(1);M.HPC.PRMapSurge=head_to_map(ns.^2*head(1));
assert(numel(r)==numel(phi));
% Benchmark-constrained surrogate turbine efficiency surface. The design
% point is the efficiency peak, rather than a low-efficiency point whose
% multiplicative scaling raised the inherited map peak to 96.46%.
% Curvature is an explicit modeling assumption, NOT a digitized OEM map.
% Retain inherited corrected-flow capacity and map domain for this iteration.
% Rev B: include the design speed explicitly and make the efficiency ridge
% follow U/C0, rather than independently imposing peaks in speed and PR.
% gamma=1.33 is ONLY a surrogate-map shape parameter. Cycle uses NASA properties.
oldn=M.HPT.NcVec;oldw=M.HPT.WcArray;
M.HPT.NcVec=sort(unique([oldn(:);65]))';
M.HPT.WcArray=interp1(oldn,oldw,M.HPT.NcVec,'linear');
[pr,nc]=meshgrid(M.HPT.PRVec,M.HPT.NcVec);
prd=4*.96*.99/1.04;prphysical=1+(pr-1)*(prd-1)/4;
a=(1.33-1)/1.33;
ratio=(nc/65).*sqrt((1-prd^(-a))./(1-prphysical.^(-a)));
M.HPT.EffArray=.85-.12*(ratio-1).^2-.012*((prphysical-prd)/prd).^2;
assert(all(M.HPT.EffArray(:)>0)&max(M.HPT.EffArray(:))<=.85);
end
function a=head_to_map(q)
P=14.695951;T=518.67;h=TMATS.t2h(T,0);s=TMATS.pt2s(P,T,0);
dh=TMATS.t2h(benchmark_sp2t(s,4*P,0),0)-h;a=zeros(size(q));
for k=1:numel(q)
 pr=fzero(@(pr) TMATS.t2h(benchmark_sp2t(s,pr*P,0),0)-h-dh*q(k),[1 50]);
 a(k)=1+22*(pr-1)/3;
end
end
