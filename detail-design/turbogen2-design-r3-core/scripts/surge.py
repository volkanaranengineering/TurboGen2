"""Surge margin over the envelope. Rline 1.0 of the committed compressor map is taken as the surge line; diffuser vanes are not in that map."""
from cycle import *
def bi(d,key,n,R):
    S,L=d['speed'],d['Rline'];i=max(0,min(len(S)-2,sum(s<=n for s in S)-1));j=max(0,min(len(L)-2,sum(l<=R for l in L)-1))
    a=(n-S[i])/(S[i+1]-S[i]);b=(R-L[j])/(L[j+1]-L[j]);t=d[key]
    return (1-a)*((1-b)*t[i][j]+b*t[i][j+1])+a*((1-b)*t[i+1][j]+b*t[i+1][j+1])
D=json.load(open(__import__('pathlib').Path(__file__).resolve().parents[2]/'turbogen2-solver/tgcycle/data/TG200.json'))['compressor']
K=[k for k in D if k.startswith('PR')][0]
def sm(r):
    n=r['C_Nc'];q=lambda k,R:bi(D,k,n,R)
    return 100*(q(K,1.0)/q(K,r['Rline'])*q('Wc_lbm_s',r['Rline'])/q('Wc_lbm_s',1.0)-1),100*(q(K,1.0)/q(K,r['Rline'])-1)
if __name__=='__main__':
    for k in(200,400):
        t,m=design(k)
        for d in(0,-.03,-.06):
            m.d_eta_turbine=d;e=envelope(m);z=min((sm(r)[0],r['ft'],r['delta_C']) for r in e);a=solve(m,Ambient(0,0));h=solve(m,Ambient(0,0),.5)
            print(k,d,'points',len(e),'valid',sum(bool(r['valid']) for r in e),'lowest margin %.1f%% at %.0f ft %+.0f C'%z,'sea ISA %.1f%% %.1f kg/h; half load %.1f kg/h, margin %.1f'%(sm(a)[0],a['fuel_kg_h'],h['fuel_kg_h'],sm(h)[0]),'hot ceiling %.1f'%solve(m,Ambient(20000,20))['fuel_kg_h'],'T4 max %.0f'%max(r['T4_K'] for r in e),'I %.0f'%max(r['line_A'] for r in e),'rpm %.0f..%.0f'%(min(r['rpm'] for r in e),max(r['rpm'] for r in e)))
