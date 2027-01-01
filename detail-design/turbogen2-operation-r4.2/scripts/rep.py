import numpy as np
a=np.load('run.npy');t=a[:,0]
print('max T4C',a[:,3].max()-273.15,t[a[:,3].argmax()],'res',a[:,14].max(),'fuel kg',np.trapezoid(a[:,2],t)/3600,'kWh',np.trapezoid(np.maximum(a[:,7],0),t)/3600,'starter kJ batt',-np.trapezoid(np.minimum(a[:,7],0),t),'brake kJ 170-184',np.trapezoid(a[(t>170)&(t<184),13],dx=.02))
print('light',t[np.argmax(a[:,2]>0)],'starter end',t[(a[:,8]>0)].max(),'idle first',t[np.argmax(a[:,1]>32900)])
for lo,hi in((3,15),(15,30),(56,72),(72,92),(92,130),(130,135),(135,170),(170,175),(184,188),(193,197),(201,205),(210,217),(217,250),(252,268),(268,300)):
    m=(t>=lo)&(t<hi);print(lo,hi,'rpm %.0f-%.0f (%.1f..%.1f%%) fuel %.1f-%.1f T4C %.0f-%.0f kW %.0f-%.0f R %.2f-%.2f brake %.0f | end rpm %.0f fuel %.1f T4 %.0f'%(a[m,1].min(),a[m,1].max(),a[m,1].min()/428.833-100,a[m,1].max()/428.833-100,a[m,2].min(),a[m,2].max(),a[m,3].min()-273,a[m,3].max()-273,a[m,7].min(),a[m,7].max(),a[m,10].min(),a[m,10].max(),a[m,13].max(),a[m,1][-1],a[m,2][-1],a[m,3][-1]-273))
for q in(6,6.5,7,7.5,8,9,10,11,14,18,19,27):r=a[int(q*50)];print(q,r[:4].round(1),r[7].round(1))
