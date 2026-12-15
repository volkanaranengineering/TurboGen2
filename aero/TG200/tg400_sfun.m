function tg400_sfun(block)
% R2018b Level-2 adapter. No EMTAT binaries or newer Simulink dependency.
block.NumDialogPrms=1;block.NumInputPorts=2;block.NumOutputPorts=1;
block.SetPreCompInpPortInfoToDynamic;block.SetPreCompOutPortInfoToDynamic;
for k=1:2,block.InputPort(k).Dimensions=1;block.InputPort(k).DirectFeedthrough=true;end
block.OutputPort(1).Dimensions=32;block.NumContStates=5;block.SampleTimes=[0 0];
block.SimStateCompliance='DefaultSimState';
block.RegBlockMethod('InitializeConditions',@init);
block.RegBlockMethod('Outputs',@outputs);block.RegBlockMethod('Derivatives',@derivatives);
end
function init(b)
p=b.DialogPrm(1).Data;
x=[0;p.Vref;0;p.Tcool_K;p.Tcool_K];
if isfield(p,'rated_initial_state'),x=p.rated_initial_state;end
b.ContStates.Data=x;
end
function outputs(b)
b.OutputPort(1).Data=tg400_core(b.InputPort(1).Data,b.InputPort(2).Data,b.ContStates.Data,b.DialogPrm(1).Data);
end
function derivatives(b)
[~,d]=tg400_core(b.InputPort(1).Data,b.InputPort(2).Data,b.ContStates.Data,b.DialogPrm(1).Data);b.Derivatives.Data=d;
end

