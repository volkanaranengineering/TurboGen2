function P=shaft_loss_400(N,D)
% Explicit provisional bearing/windage/iron/auxiliary loss budget, heat to ambient.
% Not an identified component loss map. Set both coefficients to zero for ideal case.
n=max(N,0)/D.N_rpm;P=D.parasitic_N2_W*n.^2+D.parasitic_N3_W*n.^3;
end
