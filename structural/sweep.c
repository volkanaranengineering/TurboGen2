/* Implicit midpoint in a rotating coordinate frame. Inputs use SI, outputs micrometres and N. */
#include <math.h>
#include <complex.h>
#define MAX 20
typedef double complex Z;
#ifdef _WIN32
__declspec(dllexport)
#endif
void integrate(int n,int nf,int no,int nt,double step,double W,double duration,int down,double U,double k,double c,
 const double *a,const double *g,const double *D,const double *P,const double *H,const double *B,
 const Z *q0,double *out){
 Z q[MAX][4]={0},v[MAX][4]={0},L[MAX][MAX],r[MAX][4];
 const double d=step/2,pi=acos(-1.);
 for(int i=0;i<n;i++)for(int j=0;j<nf;j++){
  q[i][j]=q0[i*nf+j];v[i][j]=I*(down?W:0)*q[i][j];
 }
 for(int l=0;l<=nt;l++){
  for(int h=0;h<no+2;h++){
   double mag=0;
   for(int j=0;j<nf;j++){
    Z x=0;
    for(int i=0;i<n;i++)x+=h<no?H[h*n+i]*q[i][j]*1e6:B[(h-no)*n+i]*(k*q[i][j]+c*v[i][j]);
    mag+=cabs(x);
   }
   out[l*(no+2)+h]=mag;
  }
  if(l==nt)break;
  double t=fmin((l+.5)*step/duration,1),w=W*(1+(down?1:-1)*cos(pi*t))/2;
  double alpha=(down?-1:1)*W*pi*sin(pi*t)/(2*duration);
  Z z=1+I*w*d,f=d*U*(w*w-I*alpha);
  for(int i=0;i<n;i++){
   for(int b=0;b<n;b++)L[i][b]=d*(D[i*n+b]-I*w*g[i*n+b]);
   L[i][i]+=z+d*d*a[i]/z;
   for(int j=0;j<nf;j++)r[i][j]=v[i][j]-d*a[i]*q[i][j]/z+f*P[i*nf+j];
  }
  /* Complex symmetric matrix with positive definite Hermitian part. */
  for(int i=0;i<n;i++){
   Z inv=1./L[i][i];
   for(int b=i+1;b<n;b++){
    Z m=L[b][i]*inv;
    for(int y=i+1;y<n;y++)L[b][y]-=m*L[i][y];
    for(int j=0;j<nf;j++)r[b][j]-=m*r[i][j];
   }
  }
  for(int i=n-1;i>=0;i--)for(int j=0;j<nf;j++){
   Z y=r[i][j];
   for(int b=i+1;b<n;b++)y-=L[i][b]*r[b][j];
   r[i][j]=y/L[i][i];
   q[i][j]=2*(q[i][j]+d*r[i][j])/z-q[i][j];
   v[i][j]=2*r[i][j]-v[i][j];
  }
 }
}
