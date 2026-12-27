# places the new passages in the finished timeline, gives the voice a light warm film-style finish, and rewrites subtitles
import json,re,subprocess,numpy as np,soundfile as sf,narration as N
O=json.load(open('start.json'));F={'w':('video7',6457),'m':('mfg7',6720)}
ff=lambda q:f'{int(q//3600):02d}:{int(q//60)%60:02d}:{q%60:06.3f}'.replace('.',',')
for tag,S in(('w',N.W),('m',N.M)):
    d,n=F[tag];r=44100;A=np.zeros(int(n/30*r));q=[];j=1;end=0
    for i,(t,x) in enumerate(S):
        a,r=sf.read(f'wav_s/{tag}{i:02d}.wav');s=O[tag][i];k=int(s*r);assert s>end+.15,(tag,i,s,end);end=s+len(a)/r
        a=a/np.sqrt(np.mean(a[abs(a)>.01]**2))*.1;A[k:k+len(a)]+=a[:len(A)-k]
        for u,v in (('Te Ge iki yüz','TG200'),('iki yüz kilovat','200 kilovat'),('volkan aran','“volkanaran”'),('kırk beş bin','45.000'),('doksan üç','93'),('dört nokta iki','4·2')):x=x.replace(u,v)
        P=re.split(r'(?<=[.;]) ',x);T=sum(map(len,P));c=s
        for p in P:
            D=len(a)/r*len(p)/T;p=p.replace('4·2','4.2')
            if len(p)>46:w=p.split();h=min(range(1,len(w)),key=lambda k:abs(len(' '.join(w[:k]))-len(p)/2));p=' '.join(w[:h])+'\n'+' '.join(w[h:])
            q.append(f'{j}\n{ff(c)} --> {ff(c+D)}\n{p}\n');j+=1;c+=D
    o=f'/home/user/{d}/';sf.write(o+'v2_raw.wav',A,r);open(o+'tr2.srt','w').write('\n'.join(q));print(tag,'last word',round(end,1),'of',round(n/30,1))
    subprocess.run(['ffmpeg','-y','-v','error','-i',o+'v2_raw.wav','-af','highpass=f=55,equalizer=f=140:t=q:w=0.9:g=2.5,equalizer=f=3200:t=q:w=1:g=1.2,deesser=i=0.25,acompressor=threshold=-20dB:ratio=2.2:attack=15:release=180:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=9','-ar','48000',o+'voice2.wav'],check=True)
