from build import *
for k in (200,400):
 out=Path(f'TG{k}');src=Path('../aero')/out
 for folder in ['SimSetup','native_nozzle']:shutil.copytree(src/folder,out/folder,dirs_exist_ok=True)
 for p in src.glob('*'):
  if p.suffix in ('.m','.mexw64','.txt') or p.name in ('map.csv','rows.csv','reference.csv'):
   if p.stem not in ('aero_batch','loss_batch'):shutil.copy(p,out/p.name)
 (out/f'TG{k}_Refined.mdl').write_bytes((src/f'TG{k}_Cooled.mdl').read_bytes().replace(b'_Cooled',b'_Refined'))
 def change(f,a,b):
  p=out/f;s=p.read_text();assert a in s;p.write_text(s.replace(a,b))
 change('run_duty.m','_Cooled','_Refined')
 change('install_map.m','MWS.top_level=pwd;',"""MWS.top_level=pwd;
A=readtable('compressor.csv');C=MWS.HPC;
C.NcVec=unique(A.speed)';C.RlineVec=unique(A.Rline)';
shape=[numel(C.RlineVec) numel(C.NcVec)];
C.WcArray=reshape(A.Wc,shape)'/.45359237;
C.PRArray=reshape(A.PR,shape)';C.EffArray=reshape(A.eta,shape)';
C.s_Wc=1;C.s_PR=1;C.s_eff=1;C.s_Nc=A.Nref(1);
% Only the normalised speed interval [0.84,1.06] is a calculated boundary.
% Linearly continue for the unused constant-flow diagnostic, never for validation.
B=readtable('peaks.csv');B=B(B.speed<=1.06,:);
C.WcMapSurge=[B.Wc' max(A.Wc)*1.05]/.45359237;
C.PRMapSurge=interp1(B.Wc,B.PR,C.WcMapSurge*.45359237,'linear','extrap');
MWS.HPC=C;""")
 change('verify_envelope.m','c.T5_K pass','c.T5_K c.Rline c.etaC pass')
 change('verify_envelope.m',"'T5_K','valid'","'T5_K','Rline','etaC','valid'")
 (out/'matched_batch.m').write_text((src/'aero_batch.m').read_text().replace('aero_batch','matched_batch').replace('AERO_COMPLETE','MATCH_COMPLETE'))


 change('check_duty.m','trace=table(t,N,',"""wc=raw.s2.W.Data(:)*.45359237.*sqrt(raw.s2.Tt.Data(:)/518.67)./(raw.s2.Pt.Data(:)/14.695951);
trace=table(t,N,""")
 change('check_duty.m','flow,nc,pr,tn,tp,','flow,nc,pr,tn,tp,wc,')
 change('check_duty.m',"'T_Nc','T_PR'","'T_Nc','T_PR','Wc'")
