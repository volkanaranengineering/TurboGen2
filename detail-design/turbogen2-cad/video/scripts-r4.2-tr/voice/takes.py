# several takes per line; keeps the one that speech recognition understands best
import sys,re,difflib,warnings; warnings.filterwarnings('ignore'); sys.path[:0]=['/home/user/tts','/home/user/tr']
from t import say; from asr import hear; import narration as N, shutil, os
os.makedirs('takes',exist_ok=True)
NUM=[('iki yüz kilovat','200 kw'),('te ge iki yüz','tg200'),('kırk beş bin','45000'),('doksan üç','93'),('dört nokta iki','4.2'),('on altı','16'),('on iki','12'),('volkan aran','volkanaran'),('birinci','1'),(' iki ',' 2 '),(' üç ',' 3 '),(' dört ',' 4 '),(' beş ',' 5 ')]
def n(s):
    s=s.replace('İ','i').replace('I','ı').lower().replace('45.000','45000')
    s=' '+re.sub(r'[^\wçğıöşü. ]','',s)
    for a,b in NUM: s=s.replace(a,b)
    return re.sub(r'[ .]','',s.replace('volkan aran','volkanaran'))
for tag,S in(('w',N.W),('m',N.M)):
    for i,(t,x) in enumerate(S):
        best=(0,);
        for k in range(7):
            f=f'takes/{tag}{i:02d}_{k}.wav'; say('fettah',x,f,1.06 if k%2 else 1.02,noise_scale=[.667,.45,.55,.3][k%4],noise_w_scale=[.8,.6,.5,.4][k%4])
            h=hear(f); q=difflib.SequenceMatcher(None,n(x),n(h),autojunk=False).ratio()
            if q>best[0]: best=(q,f,h)
            if q>.985: break
        shutil.copy(best[1],f'wav/{tag}{i:02d}.wav'); print(f'{tag}{i:02d} {best[0]:.3f} {best[2]}',flush=True)
