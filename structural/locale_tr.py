"""ReportLab Turkish text layer for Volume II."""
from pathlib import Path
import re,sys
from collections import defaultdict

active='--tr' in sys.argv or '--index' in sys.argv
src=defaultdict(list);known={};tr=defaultdict(list)
if active and '--index' not in sys.argv:
 for t in Path('metin_tr.txt').read_text(encoding='utf-8-sig').splitlines():
  if t.startswith('@'):p=int(t[1:]);continue
  if t.strip():tr[p].extend(x.strip() for x in t.split('|'))
def upper(t):return t.replace('i','İ').replace('ı','I').upper()
def number(t):
 return re.sub(r'(?<=\d)[,.](?=\d)',lambda m:' ' if m[0]==',' else ',',t)
def loc(t,p):
 t=str(t)
 if not active:return t
 t=' '.join(t.split())
 if not t:return t
 if t in known:return known[t]
 if not re.search('[a-zA-Z]{2}',t) or re.fullmatch(r'(TG)?\d+ (V|kW|rpm|kg|mm|N|MPa|V DC)',t):return number(t)
 if t.startswith('ENGINEERING THESIS'):return 'MÜHENDİSLİK TEZİ    /    GÖZDEN GEÇİRİLMİŞ TÜRKÇE BASIM                        CİLT II    SÜRÜM D'
 if t.startswith('TURBOGEN2 / ENGINEERING'):return 'TURBOGEN2     /     MÜHENDİSLİK TEZİ                                 CİLT II'
 if t=='TURBOGEN2 / VOLUME II':return 'TURBOGEN2   /   CİLT II'
 if t=='TG200 + TG400':return t
 src[p].append(t)
 u=t if '--index' in sys.argv else tr[p][len(src[p])-1]
 if u=='~':u=t
 known[t]=u
 return u
def finish_tr():
 if not active:return
 if '--index' in sys.argv:
  with open('../../tmp/pdfs/index_tr.txt','w',encoding='utf-8') as f:
   for p,lines in src.items():
    f.write('@'+str(p)+'\n'+'|'.join(t[:43] if len(t)>65 else t for t in lines)+'\n')
 else:
  for p,lines in src.items():assert len(lines)==len(tr[p]),(p,len(lines),len(tr[p]))
