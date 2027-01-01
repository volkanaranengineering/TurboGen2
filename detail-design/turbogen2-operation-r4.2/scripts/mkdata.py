import numpy as np,json,sys
sys.path.insert(0,'/home/user/voice');import narration as N
a=np.load('/home/user/sim/run.npy');t=a[:,0];F=np.arange(0,9001)/30
g=lambda k:np.interp(F,t,a[:,k])
d=dict(rpm=g(1),fuel=g(2),T=g(3)-273.15,kW=g(7),bleed=g(12),st=g(8),brake=g(13))
mn=[];o=0
for q in d['fuel']:o=1 if q>22 else 0 if q<18 else o;mn.append(o)
d['main']=np.array(mn);ph=np.cumsum(d['rpm']/45000)/30;d['ph']=ph
json.dump(dict(V0=N.V0,END=N.END,**{k:[round(float(x),4) for x in v] for k,v in d.items()}),open('run.json','w'));print(len(F),N.END)
