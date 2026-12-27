"""First blade frequencies (flap and edge beam modes with centrifugal stiffening) against engine orders and vane passing."""
import numpy as np
from math import *
from scipy.linalg import eigh
from cycle import *
from blades import RHO,TAPER,FILL
def modes(q,s,tp,rpm,E,fill=.115,c=.022,N=31,sti=1.):
    c*=s;L=(q['tip_mm']-q['hub_mm'])/2e3;rh=q['hub_mm']/2e3
    A0=pi*((rh+L)**2-rh**2)*c*fill/N/(L*(1+tp)/2);w=rpm*pi/30;n=40;h=L/n
    K=np.zeros((2*n+2,)*2);M=K.copy();Ke=K.copy()
    for i in range(n):
        x=(i+.5)*h;A=A0*(1-(1-tp)*x/L);cc=c*(1-.12*x/L);t=A/(.68*cc);I=.042*cc*t**3*1.35     # 1.35 camber stiffening
        xs=np.linspace(x,L,60);T=RHO*w*w*np.trapezoid(A0*(1-(1-tp)*xs/L)*(rh+xs),xs)
        sl=slice(2*i,2*i+4);k=np.array([[12,6*h,-12,6*h],[6*h,4*h*h,-6*h,2*h*h],[-12,-6*h,12,-6*h],[6*h,2*h*h,-6*h,4*h*h]])
        g=np.array([[36,3*h,-36,3*h],[3*h,4*h*h,-3*h,-h*h],[-36,-3*h,36,-3*h],[3*h,-h*h,-3*h,4*h*h]])
        m=np.array([[156,22*h,54,-13*h],[22*h,4*h*h,13*h,-3*h*h],[54,13*h,156,-22*h],[-13*h,-3*h*h,-22*h,4*h*h]])
        K[sl,sl]+=E*I/h**3*k+T/(30*h)*g;Ke[sl,sl]+=E*.045*t*cc**3/h**3*k+T/(30*h)*g;M[sl,sl]+=RHO*A*h/420*m
    f=lambda K:np.sqrt(eigh(K[2:,2:],M[2:,2:],eigvals_only=True)[:3])/2/pi
    return f(K),f(Ke)
if __name__=='__main__':
    t,m=design(200)
    for q,tp,fl,E in zip(t.rows[1::2],TAPER,FILL,(95e9,102e9,108e9)):
        for rpm in(40500,45000):
            a,b=modes(q,1,tp,rpm,E,fl);print(q['row'],rpm,'flap',a.round(),'edge',b.round(),'EO',(a/(rpm/60)).round(2),(b/(rpm/60)).round(2))
