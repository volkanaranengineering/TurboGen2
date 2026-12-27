"""TG200 impeller: solid web, integral bosses with blind threaded holes. Ti-6Al-2Sn-4Zr-2Mo."""
from fe import *
w0=45000*np.pi/30;RHO=4540
def hub():  # hub line, ellipse quarter from (22,-48) to (107.93,+8)
    a=np.linspace(0,np.pi/2,22);return [(107.93-(107.93-22)*np.cos(x),-48+56*np.sin(x)) if 0 else (22+(107.93-22)*(1-np.cos(x)),-48+56*np.sin(x)) for x in a]
def poly(h=1.):
    H=hub();back=lambda r:12+ (24-12)*((108-r)/(108-34))**1.6
    o=[(0,-52,1.5),(7,-52,1),(7,-72,1),(19,-72,1),(19,-52,1.),(20.5,-49,.8)]+[(r,z,1.2) for r,z in H]
    o+=[(107.93,12,1.2)]+[(r,back(r),1.3) for r in np.linspace(100,36,12)]
    o+=[(33,25.5,1),(31,28,.8),(30,32,.8),(30,48,1),(7,48,1),(7,30,.8),(7.,28.5,.7),(0,28,1.2)]
    return [(r,z,s*h) for r,z,s in o]
def imp(k=1.,h=1.):
    m=mesh(poly(h),2.5);w=w0*k;H=np.array(hub())
    b=lambda r:np.interp(r,[22,60,107.93],[45,24,11.])
    onhub=lambda x:(x[0]>22.01)&(x[0]<107.9)&(abs(x[1]-np.interp(x[0],H[:,0],H[:,1]))<.4)
    nb=lambda r:np.where(r<55,15,30)
    # blade pull in the radial direction per unit hub surface, 1.3 mm mean thickness
    f=lambda x:RHO*1e-12*nb(x[0])*1.3*b(x[0])/(2*np.pi*x[0])*w*w*(x[0]+.3*b(x[0]))
    T=lambda x:330+(500-330)*np.clip((x[0]-22)/86,0,1)
    r=run(m,105e3,.32,RHO,8.6e-6,w,lambda x:T(x)-293,[(onhub,f,lambda x:0*x[0])],pin=(30,48));r['T']=T(r['x']);return r
if __name__=='__main__':
    for k,h in((1,1.2),(1,.8),(1.2,1.)):
        r=imp(k,h);y=np.interp(r['T'],[293,590],[860,585]);q=r['vm']/y;i=np.unravel_index(q.argmax(),q.shape)
        sel=lambda x:x[1]>-52;print('speed %.1f el %d mass(no blades) %.3f kg  vM %.0f at r=%.1f z=%.1f T=%.0f ratio %.2f mean hoop %.0f'%(k,r['n'],(r['dx']*r['x'][0]).sum()*2*np.pi*RHO*1e-9,r['vm'][i],r['x'][0][i],r['x'][1][i],r['T'][i],q.max(),avghoop(r,sel)))
        for a,b,n in((-72,-53,'front boss'),(33,50,'rear boss')):
            s=(r['x'][1]>a)&(r['x'][1]<b);print('  ',n,'max vM %.0f'%r['vm'][s].max())
