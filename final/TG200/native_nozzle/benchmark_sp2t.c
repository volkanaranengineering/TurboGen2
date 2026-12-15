#include "mex.h"
extern double sp2tc(double, double, double);
void mexFunction(int nlhs,mxArray *plhs[],int nrhs,const mxArray *prhs[]){
 if(nrhs!=3 || nlhs>1) mexErrMsgIdAndTxt("TG400:Arguments","Expected entropy, pressure and FAR scalars.");
 for(int k=0;k<3;k++) if(!mxIsDouble(prhs[k]) || mxIsComplex(prhs[k]) || mxGetNumberOfElements(prhs[k])!=1)
   mexErrMsgIdAndTxt("TG400:Arguments","Inputs must be real double scalars.");
 plhs[0]=mxCreateDoubleScalar(sp2tc(mxGetScalar(prhs[0]),mxGetScalar(prhs[1]),mxGetScalar(prhs[2])));
}
