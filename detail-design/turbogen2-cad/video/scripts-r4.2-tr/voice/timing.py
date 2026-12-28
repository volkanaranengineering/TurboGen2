# stretches the original animation so that every passage has time to be spoken; writes frames.json, the voice track and subtitles
import json,sys,numpy as np,soundfile as sf,subprocess
from scipy.interpolate import PchipInterpolator
import narration as N
LEAD,GAP,FPS=.45,.5,30
ff=lambda q:f'{int(q//3600):02d}:{int(q//60)%60:02d}:{q%60:06.3f}'.replace('.',',')
for tag,S,d,ASP in(('w',N.W,'video6',0),('m',N.M,'mfg6',0)):
    out=[0.];cl=[]
    for i,(t,x) in enumerate(S):
        a,r=sf.read(f'wav/{tag}{i:02d}.wav');k=np.flatnonzero(abs(a)>.012);a=a[max(0,k[0]-500):k[-1]+1800];a[-400:]*=np.linspace(1,0,400)
        e=S[i+1][0] if i+1<len(S) else N.END[tag];pre=LEAD+(.6 if i==0 else 0);L=max((e-t)*.92,len(a)/r+pre+GAP+(1.6 if i+1==len(S) else 0))
        cl.append((out[-1]+pre,a,x,(L/(e-t))));out.append(out[-1]+L)
    n=round(out[-1]*FPS);f=PchipInterpolator(out,[t for t,_ in S]+[N.END[tag]]);m=np.clip(f(np.arange(n)/FPS),0,N.END[tag]);assert (np.diff(m)>=0).all()
    json.dump([round(float(v),4) for v in m],open(f'/home/user/{d}/frames.json','w'))
    A=np.zeros(int(n/FPS*r)+1)
    for s,a,_,_ in cl:i=int(s*r);A[i:i+len(a)]+=a[:len(A)-i]
    sf.write(f'/home/user/{d}/voice_raw.wav',A,r)
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'/home/user/{d}/voice_raw.wav','-af','highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=9','-ar','48000',f'/home/user/{d}/voice.wav'],check=True)
    q=[];j=1
    for s,a,x,_ in cl:
        import re
        x=x.replace('Te Ge iki yüz','TG200').replace('iki yüz kilovat','200 kilovat').replace('volkan aran','“volkanaran”').replace('kırk beş bin','45.000').replace('doksan üç','93').replace('dört nokta iki','4.2')
        P=re.split(r'(?<=[.;]) ',x.replace('4.2 ','4·2 '));T=sum(map(len,P));c=s
        for p in P:
            D=len(a)/r*len(p)/T;p=p.replace('4·2','4.2')
            if len(p)>46:w=p.split();h=min(range(1,len(w)),key=lambda k:abs(len(' '.join(w[:k]))-len(p)/2));p=' '.join(w[:h])+'\n'+' '.join(w[h:])
            q.append(f'{j}\n{ff(c)} --> {ff(c+D)}\n{p}\n');j+=1;c+=D
    open(f'/home/user/{d}/tr.srt','w').write('\n'.join(q))
    print(tag,n,'frames',round(n/FPS,1),'s; stretch',' '.join(f'{c[3]:.2f}' for c in cl))
