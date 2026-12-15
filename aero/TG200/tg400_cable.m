function c=tg400_cable(Psource,Vbus,R)
% Exact positive root of Psource = Vbus*I + R*I^2.
% Avoid artificial one-step cable delay; no algebraic loop is required.
assert(Vbus>0&&R>=0&&Psource>=0,'Invalid cable operating point.');
c.I_A=2*Psource/(Vbus+sqrt(Vbus^2+4*R*Psource));
c.loss_W=R*c.I_A^2;c.Vsource_V=Vbus+R*c.I_A;c.bus_W=Vbus*c.I_A;
end
