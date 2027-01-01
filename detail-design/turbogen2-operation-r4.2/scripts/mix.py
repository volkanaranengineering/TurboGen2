"""places the passages at their fixed video times, same voice finish as the earlier videos, writes subtitles"""
import re,subprocess,numpy as np,soundfile as sf,narration as N
ff=lambda q:f'{int(q//3600):02d}:{int(q//60)%60:02d}:{q%60:06.3f}'.replace('.',',')
r=44100;A=np.zeros(int(N.END*r));q=[];end=0
for k,s,x in N.N:
    a,r=sf.read(f'wav/{k}.wav');assert s>end+.2,(k,s,end);end=s+len(a)/r;assert end<N.END-.8,(k,end);print(k,round(s,1),round(end,1))
    a=a/np.sqrt(np.mean(a[abs(a)>.01]**2))*.1;i=int(s*r);A[i:i+len(a)]+=a;D0=len(a)/r
    for u,v in N.SUB:x=x.replace(u,v)
    P=re.split(r'(?<=[.;]) (?=[^0-9]|[0-9])',x);T=sum(map(len,P));c=s
    for p in P:
        D=D0*len(p)/T;H=[p]
        if len(p)>92:w=p.split();h=min(range(1,len(w)),key=lambda i:abs(len(' '.join(w[:i]))-len(p)/2)-(12 if w[i-1][-1]==',' else 0));H=[' '.join(w[:h]),' '.join(w[h:])]
        for y in H:
            d=D*len(y)/sum(map(len,H))
            if len(y)>46:w=y.split();h=min(range(1,len(w)),key=lambda i:abs(len(' '.join(w[:i]))-len(y)/2));y=' '.join(w[:h])+'\n'+' '.join(w[h:])
            q.append(f'{len(q)+1}\n{ff(c)} --> {ff(c+d)}\n{y}\n');c+=d
sf.write('raw.wav',A,r);open('tr.srt','w').write('\n'.join(q))
subprocess.run(['ffmpeg','-y','-v','error','-i','raw.wav','-af','highpass=f=55,equalizer=f=140:t=q:w=0.9:g=2.5,equalizer=f=3200:t=q:w=1:g=1.2,deesser=i=0.25,acompressor=threshold=-20dB:ratio=2.2:attack=15:release=180:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=9','-ar','48000','voice.wav'],check=True)
