"""First flap mode of the impeller full blade at the leading edge, as a tapered radial beam strip. TG200, Ti-6242 at about 330 K.
Lower-bound style estimate: the strip ignores support from the blade behind it and from blade twist."""
import numpy as np
from math import pi
from scipy.linalg import eigh
RHO,E=4540.,112e9
def f1(tr,tt,rpm,rh=.022,rt=.067,n=40):
    L=rt-rh;h=L/n;w=rpm*pi/30;K=np.zeros((2*n+2,)*2);M=K.copy();t=lambda x:tr+(tt-tr)*x/L
    for i in range(n):
        x=(i+.5)*h;a=t(x);xs=np.linspace(x,L,60);T=RHO*w*w*np.trapezoid(t(xs)*(rh+xs),xs);sl=slice(2*i,2*i+4)
        k=np.array([[12,6*h,-12,6*h],[6*h,4*h*h,-6*h,2*h*h],[-12,-6*h,12,-6*h],[6*h,2*h*h,-6*h,4*h*h]])
        g=np.array([[36,3*h,-36,3*h],[3*h,4*h*h,-3*h,-h*h],[-36,-3*h,36,-3*h],[3*h,-h*h,-3*h,4*h*h]])
        m=np.array([[156,22*h,54,-13*h],[22*h,4*h*h,13*h,-3*h*h],[54,13*h,156,-22*h],[-13*h,-3*h*h,-22*h,4*h*h]])
        K[sl,sl]+=E/(1-.32**2)*a**3/12/h**3*k+T/(30*h)*g;M[sl,sl]+=RHO*a*h/420*m
    return np.sqrt(eigh(K[2:,2:],M[2:,2:],eigvals_only=True)[:2])/2/pi
def root_stress(tr,tt,rpm,rh=.022,rt=.067):
    xs=np.linspace(0,rt-rh,400);t=tr+(tt-tr)*xs/(rt-rh);return RHO*(rpm*pi/30)**2*np.trapezoid(t*(rh+xs),xs)/tr/1e6
if __name__=='__main__':
    for tr,tt in((1.3,1.3),(1.8,.8),(2.2,.7),(2.6,.7),(3.0,.7),(3.4,.7)):
        o=[f1(tr*1e-3,tt*1e-3,r) for r in(0,41400,45000)]
        print('root %.1f tip %.1f mm: rest %.0f Hz; %.0f Hz (%.2f per turn) at 41,400; %.0f Hz (%.2f, second %.2f) at 45,000; root pull %.0f MPa'%(tr,tt,o[0][0],o[1][0],o[1][0]/690,o[2][0],o[2][0]/750,o[2][1]/750,root_stress(tr*1e-3,tt*1e-3,45000)))
