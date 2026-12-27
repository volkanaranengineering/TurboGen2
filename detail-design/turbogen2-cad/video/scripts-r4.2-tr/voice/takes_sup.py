# records every passage with the deep Supertonic voice (speaker 6) so that it fits the time already drawn; keeps the clearest take
import sys,re,json,difflib,shutil,os,warnings; warnings.filterwarnings('ignore'); sys.path[:0]=['/home/user/tts','/home/user/tr','/home/user/sup']
import numpy as np,soundfile as sf
from sup import say; from asr import hear; import narration as N
exec(open('/home/user/tr/takes.py').read().split("for tag,S")[0].split("exist_ok=True)")[1])
part,of=int(sys.argv[1]),int(sys.argv[2]); os.makedirs('takes_s',exist_ok=True); os.makedirs('wav_s',exist_ok=True)
room=json.load(open('room.json')); J=[(f'{t}{i:02d}',x) for t,S in(('w',N.W),('m',N.M)) for i,(_,x) in enumerate(S)]
only=sys.argv[3:]
def trim(f):
    a,r=sf.read(f);k=np.flatnonzero(abs(a)>.01);a=a[max(0,k[0]-int(.02*r)):k[-1]+int(.09*r)];a[-600:]*=np.linspace(1,0,600);return a,r
for id,x in (J[part::of] if not only else [j for j in J if j[0] in only][part::of]):
    sp=.94;best=None
    for k in range(5):
        f=f'takes_s/{id}_{k}.wav';say(6,x,f,sp);a,r=trim(f);d=len(a)/r
        if d>room[id]:
            sp=min(1.3,sp*d/room[id]*1.015)
            if k<4:continue
        q=difflib.SequenceMatcher(None,n(x),n(h:=hear(f)),autojunk=False).ratio()
        if d<=room[id] and (best is None or q>best[0]):best=(q,a,r,sp,d,h)
        if q>.992:break
    q,a,r,sp,d,h=best or (q,a,r,sp,d,'TOO LONG '+h);sf.write(f'wav_s/{id}.wav',a,r,subtype='PCM_16');print(id,f'{q:.3f} speed {sp:.2f} {d:.1f}/{room[id]:.1f}s',h,flush=True)
