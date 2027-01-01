import sys,re,difflib,os,numpy as np,soundfile as sf
from sup import say;from asr import hear;import narration as N
os.makedirs('takes',exist_ok=True);os.makedirs('wav',exist_ok=True)
E1=' bir iki üç dört beş altı yedi sekiz dokuz'.split(' ');E2=' on yirmi otuz kırk elli altmış yetmiş seksen doksan'.split(' ')
def w(k):
    if k>=1000:return ('' if k<2000 else w(k//1000))+'bin'+w(k%1000)
    return (('' if k<200 else E1[k//100])+'yüz' if k>=100 else '')+E2[k%100//10]+E1[k%10]
def n(s):
    s=s.replace('İ','i').replace('I','ı').lower().replace('tg','tege');s=re.sub(r'(\d)\.(\d{3})',r'\1\2',s).replace('%','yüzde ')
    return re.sub(r'[^a-zçğıöşü]','',re.sub(r'\d+',lambda m:w(int(m[0])),s))
p,of=int(sys.argv[1]),int(sys.argv[2]);J=[(k,x) for k,_,x in N.N if len(sys.argv)<4 or k in sys.argv[3:]]
for id,x in J[p::of]:
    best=(0,)
    for k in range(6):
        f=f'takes/{id}_{k}.wav';say(6,x,f,(.94,.94,.97,.91,.95,.92)[k]);h=hear(f);q=difflib.SequenceMatcher(None,n(x),n(h),autojunk=False).ratio()
        if q>best[0]:best=(q,f,h)
        if q>.992:break
    a,r=sf.read(best[1]);i=np.flatnonzero(abs(a)>.01);a=a[max(0,i[0]-int(.02*r)):i[-1]+int(.09*r)];a[-600:]*=np.linspace(1,0,600);sf.write(f'wav/{id}.wav',a,r,subtype='PCM_16')
    print(id,'%.3f %.1fs'%(best[0],len(a)/r),best[2],flush=True)
