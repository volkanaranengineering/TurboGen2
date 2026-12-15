function MWS = TurboGenerator_Dyn_setup_everything(varargin)
%		T-MATS -- TurboGenerator_Dyn_setup_MWS.m
% *************************************************************************
% written by Jeffryes Chapman based on work by Ryan May,Jeff Csank, and Dean K. Fredrick
% NASA Glenn Research Center, Cleveland, OH
% Feb 14th, 2012
%
% This file is run as part of setup_everything. 
% It adds all necessary paths and then calls the required variable setup scripts.
% *************************************************************************

 if(nargin == 0)  % if engName argument is not passed into setup_MWS
    MWS.engName = 'engine1';
    inputs = [];
 elseif(nargin == 1)
    inputs = varargin{1};
    MWS.engName = 'engine1';
 elseif(nargin == 2)
    inputs = varargin{1};
    MWS.engName = varargin{2};
 end
%--------- get name of starting directory ----
MWS.top_level = fileparts(mfilename('fullpath'));
% Project bootstrap: reuse the installed T-MATS libraries, isolate local setup.
tmatsRoot = getenv('TMATS_ROOT');
if isempty(tmatsRoot)
    tmatsRoot = fullfile(getenv('USERPROFILE'),'OneDrive','Belgeler','MATLAB','T-MATS_v1_3_3','T-MATS-master','Trunk');
end
assert(exist(fullfile(tmatsRoot,'TMATS_Library'),'dir') == 7, ...
    'Set TMATS_ROOT to the T-MATS Trunk directory.');
addpath(genpath(fullfile(tmatsRoot,'TMATS_Library')));
addpath(genpath(fullfile(tmatsRoot,'TMATS_Tools')));
addpath(MWS.top_level);
setupDir = fullfile(MWS.top_level,'SimSetup');
oldDir = pwd;
restoreDir = onCleanup(@() cd(oldDir));
cd(setupDir);

%--------- add necessary subdirectories to current MATLAB path
addpath(setupDir);

%------ run various setup files to get tables & constants ---------
MWS = setup_Solve_temp(MWS);	% develops variables for the iterative solver
MWS = setup_Inputs(MWS);    	% sets up input vectors
MWS = setup_HPC(MWS);           % develops variables for HPC
MWS = setup_Shaft(MWS);         % develops variables for Shaft
MWS = setup_Noz(MWS);           % develops variables for Noz
MWS = setup_HPT(MWS);           % develops variables for HPT
MWS = setup_Burner(MWS);        % develops variables for Burner
MWS = setup_Duct(MWS);          % develops variables for Duct
MWS = setup_Inlet(MWS);         % develops variables for Inlet

% if no output is specified, then just assign MWS to the workspace
if(nargout == 0)
    assignin('base','MWS',MWS);
end

% open template
% This resized model uses the component setup only; do not open the legacy template.

% loading complete
disp('** TurboGenerator_Dyn example ready to execute **')
disp('** See NASA/TM-2014-218410 for more information on model development **')






