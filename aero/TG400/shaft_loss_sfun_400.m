function shaft_loss_sfun_400(b)
b.NumDialogPrms=2;b.NumInputPorts=1;b.NumOutputPorts=1;
b.SetPreCompInpPortInfoToDynamic;b.SetPreCompOutPortInfoToDynamic;
b.InputPort(1).Dimensions=1;b.InputPort(1).DirectFeedthrough=true;
b.OutputPort(1).Dimensions=1;b.SampleTimes=[0 0];b.SimStateCompliance='DefaultSimState';
b.RegBlockMethod('Outputs',@out);
end
function out(b)
b.OutputPort(1).Data=shaft_loss_400(b.InputPort(1).Data,b.DialogPrm(1).Data)/b.DialogPrm(2).Data.hp_W;
end
