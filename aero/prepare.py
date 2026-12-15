"""Create standalone T-MATS project folders from original files without editing originals."""
from pathlib import Path
import re,os,shutil
os.chdir(Path(__file__).resolve().parent)
for k in [200,400]:
 out=Path(f'TG{k}');out.mkdir(exist_ok=True)
 src=Path('../final')/out
 for name in ['SimSetup','native_nozzle']:shutil.copytree(src/name,out/name,dirs_exist_ok=True)
 for p in src.glob('*'):
  if p.suffix in ('.txt','.mexw64') or (p.suffix=='.m' and p.stem.startswith(('tg400','shaft_loss','fuel','trim_electric','build_','TurboGenerator','load_design','check_duty'))):shutil.copy(p,out/p.name)
 mdl=(src/f'TG{k}_Altitude.mdl').read_bytes().decode('latin1').replace(f'TG{k}_Altitude',f'TG{k}_Cooled')
 for field,val in [('FBLDEN_M','on'),('C_FBD_M','D.cooling'),('C_BFht_M','1'),('C_BFPt_M','1'),('CFlwEn_M','on')]:
  mdl,n=re.subn(r'(Name\s+"'+field+r'"\s+Prompt\s+"[^"]+"\s+Value\s+")[^"]+',lambda m:m[1]+val,mdl)
  assert n==1
 (out/f'TG{k}_Cooled.mdl').write_bytes(mdl.encode('latin1'))
 def edit(name,pairs):
  s=(src/name).read_text()
  for x,y in pairs:
   assert x in s,x
   s=s.replace(x,y)
  (out/name).write_text(s)
 edit('cycle_400.m',[
 ("bleed=0;if isfield(D,'service_bleed_fraction'),bleed=D.service_bleed_fraction;end","bleed=D.cooling;"),
 ('p4=p3*','% Bleed bypasses burner. Native turbine mixes before work with map efficiency based on all returned mass.\nwg=W+f;F=f/W;h4=(W*h3+f*M.Burner.LHV*D.etaBurner)/wg;Tm=revb_h2t(h4,F);\np4=p3*'),
 ('TMATS.pt2s(p4,T4,F)','TMATS.pt2s(p4,Tm,F)'),
 ('M.HPT.PRVec)),8)','M.HPT.PRVec)),max(M.HPT.PRVec))'),('min(max(tn,60),110)','min(max(tn,min(M.HPT.NcVec)),max(M.HPT.NcVec))'),
 ('c.T3_K=', 'c.mixed_K=Tm/1.8;c.T3_K=')])
 edit('steady_project.m',[
 ('if f==1 && ((i==1) || (i==5 && dt==-20))','if f==1'),
 ("save(name,'MWS','EM','EP','D','c');","name=sprintf('trim_%d_%d.mat',alt,dt);save(name,'MWS','EM','EP','D','c');\n    if alt==20000 && dt==20,save('final_design.mat','MWS','EM','EP','D','c');end"),
 ('margin c.Rline','c.etaT c.mixed_K c.PRt margin c.Rline'),("'proxy_margin_pct'","'etaT','mixed_K','PRt','proxy_margin_pct'"),
 ('[2 1 1]','[2 .6 1]')])
 edit('verify_envelope.m',[
 ('tip=f*d.geometry.turbine_U_m_s;','tip=f*d.maxTip;'),
 ('norm(dx,Inf) pass','norm(dx,Inf) c.T3_K c.mixed_K c.PRt c.etaT c.air_lbm_s*.45359237 c.PRc c.T5_K pass'),
 ("'state_residual','valid'","'state_residual','T3_K','mixed_K','PRt','etaT','air_kg_s','PRc','T5_K','valid'"),
 ('x=[2;1;1.25];','x=[2;.6;1];')])
 edit('run_duty.m',[("if ~strcmp(point,'hot'),load([point '_trim.mat']","if ~strcmp(point,'hot'),load(['trim_' point '.mat']"),("TG%d_Altitude","TG%d_Cooled"),
 ("disp(checks);","cool=raw.s2.W.Data(:)-raw.s3.W.Data(:);\nchecks.cooling=max(abs(cool./raw.s2.W.Data(:)-D.cooling))<1e-7;\nchecks.returned=max(abs(raw.s5.W.Data(:)-raw.s4.W.Data(:)-cool))<1e-7;\ndisp(checks);"),
 ("save(fullfile(out,'simulation.mat'),'raw','MWS','EM','EP','D','checks');","writetable(table(raw.TG_speed.Time(:),cool*.45359237,raw.s3.Tt.Data(:)/1.8,raw.s4.W.Data(:)*.45359237,raw.s5.W.Data(:)*.45359237,raw.s5.Tt.Data(:)/1.8,'VariableNames',{'time_s','cooling_kg_s','T3_K','W4_kg_s','W5_kg_s','T5_K'}),fullfile(out,'cooling.csv'));")])
 for p in Path('matlab').glob('*.m'):shutil.copy(p,out/p.name)
