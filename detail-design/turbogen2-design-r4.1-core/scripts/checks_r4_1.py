"""TG200 Revision 4.1 checks: burner liner wall, turbine static rings, alternator bearing seat, bolts. Hand methods, first pass.
Run from anywhere: python3 checks_r4_1.py"""
import sys
from math import *
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'turbogen2-design-r3-core/scripts'))
from cycle import design,solve,Ambient,envelope
try:import gmsh
except Exception:sys.modules['gmsh']=type(sys)('gmsh')   # only needed for meshes, which this check does not use
import dynamics
SB=5.67e-8;kair=lambda T:.0262*(T/300)**.78;mu=lambda T:1.85e-5*(T/300)**.67
def liner(r,film=0.,tbc=0.,dome=.35,Tz=2150.,phi=1.):
    """primary-zone wall, one-dimensional balance after Lefebvre. film: effective film cooling effectiveness; tbc: m of zirconia, k 1.0"""
    P=r['P3_kPa'];T3=r['T3_K'];m=r['air_kg_s'];H=.066;AL=pi*.265*H;lb=1.8*H;out={}
    q=.068*phi
    for nm,A,D in(('outer',pi/4*(.3708**2-.332**2),.0388),('inner',pi/4*(.196**2-.168**2),.028)):
        ma=m*(1-dome)/2;hc=.020*kair(T3)/D**.2*(ma/(A*mu(T3)))**.8
        eg=1-exp(-290*P*1.7*sqrt(q*lb)*Tz**-1.5);hg=.017*kair(Tz)/(2*H)**.2*(m*dome/(AL*mu(Tz)))**.8
        lo,hi=T3,2200
        for _ in range(60):
            Tm=(lo+hi)/2  # metal
            Q=hc*(Tm-T3)+.45*SB*(Tm**4-T3**4);Th=Tm+Q*(.001/24+tbc/1.0)
            Tad=Tz-film*(Tz-T3);I=hg*(Tad-Th)+.5*SB*1.8*eg*Tz**1.5*(Tz**2.5-Th**2.5)
            if I>Q:lo=Tm
            else:hi=Tm
        out[nm]=Tm-273
    return out
def main():
    t,m=design(200);E=[]
    for name,d in(('rated',0),('turbine 6 points worse',-.06)):
        m.d_eta_turbine=d;e=envelope(m);a=max(e,key=lambda r:r['T4_K']);b=max(e,key=lambda r:r['P3_kPa'])
        for tag,r in(('hottest gas',a),('highest pressure',b)):
            print('\n%s, %s: %d ft %+d C, T3 %.0f C, T4 %.0f C, P3 %.0f kPa, air %.2f kg/s'%(name,tag,r['ft'],r['delta_C'],r['T3_K']-273,r['T4_K']-273,r['P3_kPa'],r['air_kg_s']))
            for l,kw in(('plain wall',{}),('coating 0.3 mm',dict(tbc=3e-4)),('film 0.4',dict(film=.4)),('film 0.4 + coating',dict(film=.4,tbc=3e-4)),('film 0.5 + coating',dict(film=.5,tbc=3e-4))):
                print('   liner metal C, %-20s'%l,{k:round(v) for k,v in liner(r,**kw).items()})
            # gas temperature at each static ring: power split by the design rows, dilution already in mixed temperature
            pw=[q['power_kW'] for q in t.rows if q['row'][0]=='R'];T=r['T4_K'];tot=sum(pw);dT=r['mixed_K']-r['T5_K']
            T1=r['mixed_K'];T2=T1-dT*pw[0]/tot;T3_=T2-dT*pw[1]/tot;pk=.2*(r['T4_K']-r['T3_K'])
            print('   mean gas C at nozzle 1 %.0f (hot streak +%.0f), nozzle 2 %.0f, nozzle 3 %.0f, exit %.0f'%(T-273,pk,T2-273,T3_-273,r['T5_K']-273))
    # alternator rotor with 35 mm seats
    seg,it,sup=dynamics.pma(1.)
    new=[(0,15,32,14.4,200e9,7850),(15,39,35,14.4,200e9,7850),(39,42,41,14.4,200e9,7850),(42,54,35,14.4,200e9,7850),*[q for q in seg if q[4]and q[0]>0 and q[1]<290],(214,226,35,14.4,200e9,7850),(226,229,41,14.4,200e9,7850),(229,253,35,14.4,200e9,7850),(253,290,32,14.4,200e9,7850)]
    new.sort()
    print('\nold segments',seg);print('new segments',new)
    for tag,sg in(('32 mm shaft',seg),('35 mm seats',new)):
        f,mt=dynamics.critical((sg,it,sup),1.5e7,1.);R=[]
        for at in(134,290):
            z=dynamics.response((sg,it,sup),1.5e7,6000.,1.,at,[41368,45000])[0];R.append(z.max(0).round(1).tolist())
        print(tag,'critical/rated',[round(float(x)/45000,3) for x in f],'mass %.3f'%mt,'response um, N at unbalance plane 134, 290:',R)
    vol=lambda D,H,L:pi/4*(D*D-H*H)*L*1e-9*7850
    print('added shaft mass kg %.3f'%(vol(35,32,24-0)+vol(41,32,3)+vol(35,32,12)+vol(35,32,12)+vol(41,32,3)+vol(35,32,24)))
    print('bearing speed: n.dm %.2f million mm/min (32 mm: %.2f); 45,000 of 53,000 rpm = %.0f%%; loss ratio (dm^3) %.2f'%(45000*48.5/1e6,45000*47/1e6,100*45/53,(48.5/47)**3))
    # bolts
    Y=dict(b718=1034,a286=590,wasp=795)
    print('\nstretch bolt preload/yield %.2f (718, 1034 MPa); flange bolt %.2f'%(745/Y['b718'],599/Y['b718']))
    print('preload lost by growth difference 718 to 4340 (13.3 against 12.3 e-6): front 150 K %.0f MPa, rear 300 K %.0f MPa, drum flange 400 K %.0f MPa'%(1e-6*150*2e5,1e-6*300*2e5,.5e-6*400*2e5))
    F=745*157;print('stretch bolt thread shear in the titanium impeller, 20 mm blind hole: %.0f MPa'%(F/(pi*14.7*20*.6)))
main()
