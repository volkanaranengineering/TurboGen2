function fuel_sfun_400(b)
b.NumDialogPrms=1;b.NumInputPorts=2;b.NumOutputPorts=1;
b.SetPreCompInpPortInfoToDynamic;b.SetPreCompOutPortInfoToDynamic;
for k=1:2,b.InputPort(k).Dimensions=1;b.InputPort(k).DirectFeedthrough=false;end
b.OutputPort(1).Dimensions=1;b.NumContStates=2;b.SampleTimes=[0 0];b.SimStateCompliance='DefaultSimState';
b.RegBlockMethod('InitializeConditions',@init);b.RegBlockMethod('Outputs',@out);b.RegBlockMethod('Derivatives',@deriv);
end
function init(b)
p=b.DialogPrm(1).Data;b.ContStates.Data=[p.fuel_initial;p.fuel_initial];
end
function out(b)
p=b.DialogPrm(1).Data;b.OutputPort(1).Data=min(max(b.ContStates.Data(2),p.fuel_min),p.fuel_max);
end
function deriv(b)
[~,dx]=fuel_core_400(b.InputPort(1).Data,b.InputPort(2).Data,b.ContStates.Data,b.DialogPrm(1).Data);b.Derivatives.Data=dx;
end
