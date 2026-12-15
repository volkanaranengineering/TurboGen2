#include "mex.h"
extern double h2tc(double,double);
void mexFunction(int nlhs,mxArray *plhs[],int nrhs,const mxArray *prhs[]){
 if(nrhs!=2||nlhs>1)mexErrMsgIdAndTxt("RevB:Args","Use revb_h2t(h,FAR)");
 plhs[0]=mxCreateDoubleScalar(h2tc(mxGetScalar(prhs[0]),mxGetScalar(prhs[1])));
}
