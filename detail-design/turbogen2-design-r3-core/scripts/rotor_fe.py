"""Turbine drum and impeller: axisymmetric elastic FE. z=0 is the R1 centre plane (x=691 mm on TG200)."""
from fe import *
import sys,json
w0=45000*np.pi/30
BP=(14112.,21221.,33461.); HUB=(75.25,73.3,68.55)      # blade pull N, gas-path hub radius mm (blades.py)
FT=6.;RW=(9.,9.,10.8)                                           # fir-tree height, half rim width
Rl=[h-FT for h in HUB]
R3B=4.
def drum_poly(h=1.,hc=(17.,18.,20.),hn=(8.,8.2,10.4),rs=(28.,33.),front=True):
    ri,ro=rs;zc=(0,56,112);o=[]
    o+=[(ri,-40,1*h),(49,-40,1*h),(49,-34,1*h),(ro+2,-34,.6*h),(ro,-32,.6*h)]
    for i,z in enumerate(zc):
        def side(s):
            c,n,R=hc[i],hn[i],Rl[i]
            # smooth flank: cosine blends hub half width -> neck -> rim
            q=[(ro,z+s*(c+7),.7*h),(ro+.5,z+s*(c+4),.5*h),(ro+2.,z+s*(c+1.7),.5*h),(ro+4.5,z+s*(c+.3),.6*h)]
            r0,r1,r2,r3=ro+7.,R-(10 if i<2 else R3B),R-(8 if i<2 else R3B-1.5),R-1.5
            for j in range(9):
                f=j/8;q.append((r0+(r1-r0)*f,z+s*(n+(c-n)*(1+np.cos(np.pi*f))/2),.9*h))
            for j in range(7):
                f=j/6;q.append((r2+(r3-r2)*f,z+s*(n+(RW[i]-n)*(1-np.cos(np.pi*f))/2),.6*h))
            return q+[(R,z+s*RW[i],.8*h)]
        o+=side(-1)
        o+=side(1)[::-1] if i<2 else side(1)[::-1][:-4]
    c=hc[2]
    o+=[(ro+4,112+c,.8*h),(26,112+c+1,.8*h),(19.5,112+c+3,.7*h),(17.5,112+c+8,.7*h),(17.5,190,1.5*h),(9,190,1.5*h),(9,112+c+16,.8*h),(6,112+c+11,.8*h),(0,112+c+10,1*h),(0,112-c,1.5*h)]
    for i in(1,0):
        a,b=zc[i]+hc[i],zc[i+1]-hc[i+1]
        o+=[(ri-9,b,1*h),(ri-3,b-1.2,.6*h),(ri,b-5,.6*h),(ri,a+5,.6*h),(ri-3,a+1.2,.6*h),(ri-9,a,1*h),(0,a,1.5*h),(0,zc[i]-hc[i],1.5*h)]
    o+=[(ri-9,-hc[0],1*h),(ri-3,-hc[0]-1.2,.6*h),(ri,-hc[0]-5,.6*h)]
    return o
def Tdrum(x,rim=(900,850,800),bore=(760,730,700)):
    z=x[1];r=x[0];tr=np.interp(z,[-20,0,56,112,135],[600,rim[0],rim[1],rim[2],620]);tb=np.interp(z,[-40,0,56,112,190],[600,bore[0],bore[1],bore[2],480])
    return tb+(tr-tb)*np.clip(r/68,0,1)**2
def drum(k=1.,h=1.,**kw):
    m=mesh(drum_poly(h,**kw),3.);w=w0*k;tr=[]
    for i,z in enumerate((0,56,112)):
        post=8220*np.pi*(HUB[i]**2-Rl[i]**2)*2*RW[i]*1e-9*.95*(HUB[i]+Rl[i])/2e3*w**2
        p=(31*BP[i]*k*k+post)/(2*np.pi*Rl[i]*2*RW[i])
        tr.append((lambda x,R=Rl[i]:np.isclose(x[0],R),lambda x,p=p:p+0*x[0],lambda x:0*x[0]))
    r=run(m,168e3,.29,8220,14.8e-6,w,lambda x:Tdrum(x)-293,tr,pin=(28,-40))
    r['T']=Tdrum(r['x']);r['mesh']=m;return r
def yield718(T):  # minimum 0.2% proof of forged, aged 718 (AMS 5662/5663 class): 1034 MPa at 20 C, 862 at 649 C
    return np.interp(T,[293,922],[1034,862])
def rep(r):
    z=r['x'][1]
    for i,c in enumerate((0,56,112)):
        k=abs(z-c)<22;rr=r['x'][0]
        vm=np.where(k,r['vm']/yield718(r['T']),0);j=np.unravel_index(vm.argmax(),vm.shape)
        kk=k&(rr<Rl[i])
        sr=np.where(k&(abs(rr-(Rl[i]-9.5))<1),r['s'][0],0);nr=(k&(abs(rr-(Rl[i]-9.5))<1))
        print(' disc R%d vM %.0f at r=%.1f z=%+.1f T=%.0f  ratio to min proof %.2f | mean hoop %.0f | neck radial %.0f'%(i+1,r['vm'][j],rr[j],z[j]-c,r['T'][j],vm.max(),(r['s'][2]*r['dx']*kk).sum()/(r['dx']*kk).sum(),sr.sum()/nr.sum()))
    k=(z<-34.01)&(r['x'][0]>34);print('  flange mean hoop %.0f max vM %.0f'%((r['s'][2]*r['dx']*k).sum()/(r['dx']*k).sum(),r['vm'][k].max()))
    for a,b in((-34,-20),(20,37),(77,92),(150,190)):
        k=(z>a)&(z<b);print('  z %d..%d max vM %.0f ratio %.2f'%(a,b,r['vm'][k].max(),(r['vm']/yield718(r['T']))[k].max()))
if __name__=='__main__':
    for h in(1.4,.9):
        r=drum(1.,h);print('100%% speed size %.1f elements %d mass %.3f kg'%(h,r['n'],(r['dx']*r['x'][0]).sum()*2*np.pi*8220e-9));rep(r)
    r=drum(1.2,1.);print('120%');rep(r)
