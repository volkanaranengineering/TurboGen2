"""Rebuild the report and engineering summaries from completed T-MATS exports."""
from pathlib import Path
import math,csv,json,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
os.chdir(Path(__file__).resolve().parent)
for name,font in [('R','calibri'),('B','calibrib'),('L','calibril'),('M','consola')]:
    fm.registerFont(TTFont(name,'C:/Windows/Fonts/'+font+'.ttf'))
def read(p):
    with open(p,encoding='utf-8-sig') as f:return [{a:float(b) for a,b in r.items()} for r in csv.DictReader(f)]
def write(p,r):
    with open(p,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
ks=[200,400]
W=595;H=842
ink='#112D42';teal='#006E6D';blue='#2065A2';orange='#AC4D22';gray='#486174';paper='#F0F5F7';white='#FFFFFF';rule='#D4E1E6'
pdf=Canvas('TurboGen2_Comparison.pdf',pagesize=(W,H));pdf.setTitle('TurboGen2 | Mass and fuel comparison')
def rect(x,y,w,h,color):
    pdf.setFillColor(HexColor(color));pdf.rect(x,H-y-h,w,h,stroke=0,fill=1)
def line(x,y,u,v,c=rule,w=.6):
    pdf.setStrokeColor(HexColor(c));pdf.setLineWidth(w);pdf.line(x,H-y,u,H-v)
def text(x,y,s,size=11,font='R',color=ink,align='left'):
    s=str(s);pdf.setFont(font,size);pdf.setFillColor(HexColor(color))
    if align=='right':x-=fm.stringWidth(s,font,size)
    if align=='center':x-=fm.stringWidth(s,font,size)/2
    if x+fm.stringWidth(s,font,size)>W-18 or x<18:print('EDGE',page,s)
    pdf.drawString(x,H-y,s)
def para(y,s,x=38,w=519,sz=11.3,c=gray):
    for st in simpleSplit(s,'R',sz,w):
        text(x,y,st,sz,'R',c);y+=sz*1.32
    return y
def sub(y,s):text(38,y,s,15,'B')
page=0
def start(tag,title,lead):
    global page
    if page:pdf.showPage()
    page+=1;rect(0,0,W,6,teal)
    text(38,34,'TURBOGEN2    /    OPTIMIZATION REVIEW',9,'B',teal)
    text(557,34,tag.upper(),9,'M',gray,'right');line(38,45,557,45)
    text(38,84,title,26,'B');para(109,lead)
    line(38,793,557,793);text(38,811,'T-MATS   /   15 DEC 2026      •      CONCEPT STUDY     /     REV 02',8.5,'M',gray)
    text(557,811,'%02d'%page,10,'B',teal,'right')
def table(y,headers,rows,widths,ht=22,sz=10,marks=()):
    assert sum(widths)==519,sum(widths)
    for i,row in enumerate([headers]+rows):
        mark=i-1 in marks
        rect(38,y,519,ht,ink if i==0 else '#DCF1ED' if mark else paper if i%2 else white)
        x=38
        for j,(col,w) in enumerate(zip(row,widths)):
            font='B' if i==0 or mark else 'R'
            fs=sz if i else min(sz,9.7)
            if fm.stringWidth(str(col),font,fs)>w-9:print('CELL',page,col,w)
            text(x+6 if not j else x+w-6,y+ht*.67,col,fs,font,white if i==0 else teal if mark else ink,'left' if not j else 'right');x+=w
        y+=ht
    line(38,y,557,y);return y
def note(y,title,s):
    rect(38,y,519,68,paper);rect(38,y,3,68,teal);text(50,y+18,title,11.5,'B',teal);para(y+34,s,50,493,10.3)
def graph(x,y,w,h,series,lo,hi,tmax,dec=0):
    for q in [0,.5,1]:
        yy=y+h*(1-q);line(x,yy,x+w,yy);text(x-6,yy+3,f'{lo+(hi-lo)*q:.{dec}f}',8.4,'R',gray,'right')
    for i in range(6):
        xx=x+i*w/5;text(xx,y+h+13,f'{tmax*i/5:g}',8.5,'R',gray,'center')
    for pts,col in series:
        pdf.setStrokeColor(HexColor(col));pdf.setLineWidth(1.5);p=pdf.beginPath()
        for j,(a,b) in enumerate(pts):
            xx=x+w*a/tmax;yy=y+h*(hi-b)/(hi-lo)
            if not (lo<=b<=hi):raise ValueError((page,b,lo,hi))
            (p.moveTo if not j else p.lineTo)(xx,H-yy)
        pdf.drawPath(p)
def metric(y,k,v,label):
    x=38+265*k;rect(x,y,254,73,ink);text(x+14,y+33,v,21,'B',white);text(x+14,y+55,label,10,'R','#BEE5E4')

from statistics import mean
def pct(old,new):return 100*(old-new)/old
def full(s):return [x for x in s if x['load_frac']==1]
def get(p):return json.loads(p.read_text())
p0={};p1={};trade={};mass={};summ=[];comparison=[];tr={};dynamics=[]
runs=['sea_2.5ms','seacold_2.5ms','seahot_2.5ms','cold_2.5ms','hot_2.5ms','sea_1.25ms','hot_1.25ms']
for k in ks:
    root=Path('final',f'TG{k}');old=Path('baseline',f'TG{k}')
    p0[k]=s0=read(old/'steady.csv');p1[k]=s1=read(root/'steady.csv')
    z=read(old/'sizing.csv')[0];env=read(root/'envelope.csv')
    assert len(env)==105 and all(x['valid'] and x['DC_kW']==k for x in env)
    assert len(s1)==len(s0)==19 and all(x['valid'] for x in s1)
    for a,b in zip(s0,s1):
        assert all(a[c]==b[c] for c in ['ft','delta_C','load_frac','DC_kW'])
        if a['load_frac']==1:
            v=next(u for u in env if u['ft']==b['ft'] and u['delta_C']==b['delta_C'])
            assert abs(v['fuel_kg_h']-b['fuel_kg_h'])<1e-4
        comparison.append(dict(kW=k,ft=a['ft'],delta_C=a['delta_C'],load=a['load_frac'],original_kg_h=a['fuel_kg_h'],final_kg_h=b['fuel_kg_h'],saving_pct=pct(a['fuel_kg_h'],b['fuel_kg_h']),original_T4=a['T4_K'],final_T4=b['T4_K'],original_Pc=a['Pc_kW'],final_Pc=b['Pc_kW'],original_Pt=a['Pt_kW'],final_Pt=b['Pt_kW']))
    trade[k]=a=[x for x in read(root/'trade.csv') if math.isfinite(x['score'])]
    w=min(a,key=lambda x:x['score']);assert w['selected']
    d=get(root/'design.json')['D'];d0=get(old/'design.json')['D']
    ratio=s1[-3]['air_kg_s']/s0[-3]['air_kg_s']
    assert abs(w['dry_kg']-1.15*(z['core_kg']*ratio**.8+k/6))<1e-5
    mass[k]=(z['dry_kg'],w['dry_kg'])
    def av(s):return mean(x['fuel_kg_h'] for x in full(s)[:3])
    assert abs(av(s1)-w['sea_mean'])<.0001
    summ.append(dict(kW=k,baseline_kg=z['dry_kg'],flow_estimate_kg=w['dry_kg'],mass_change_pct=pct(*mass[k]),original_method_kg=1.15*(59*((s1[-3]['Pt_kW']-s1[-3]['Pc_kW'])*math.sqrt(s1[-3]['inlet_K']/288.15)*14.696/6.759/180)**.8+k/6),old_sea_mean=av(s0),new_sea_mean=av(s1),fuel_saving_pct=pct(av(s0),av(s1)),old_exhaust_m2=d0['exhaust_area_m2'],new_exhaust_m2=d['exhaust_area_m2'],max_torque=max(x['torque_Nm'] for x in env),max_current=max(x['ac_A'] for x in env)))
    for rev,folder,design in [('original',old,d0),('final',root,d)]:
        for case in runs:
            f=folder/case
            if not f.exists() and rev=='original':continue
            ts=read(f/'trajectory.csv');checks=get(f/'checks.json')
            assert len(ts)>=4000 and all(ok for name,ok in checks.items() if name!='atmosphere'),(f,checks)
            n=ts[0]['rpm']
            row=dict(unit=k,revision=rev,case=case,peak_T4=max(x['T4_K'] for x in ts),peak_speed_pct=100*max(abs(x['rpm']/n-1) for x in ts),peak_bus_pct=100*max(abs(x['bus_V']/(2*k)-1) for x in ts),rim_m_s=max(x['rpm'] for x in ts)/design['N_rpm']*design['geometry']['turbine_U_m_s'],residual=max(x['flow_error'] for x in ts),load_error_W=max(abs(x['request_W']-x['load_W']) for x in ts),initial_fuel_kg_h=ts[0]['fuel_kg_s']*3600,inlet_check=checks['atmosphere'])
            dynamics.append(row);tr[k,rev,case]=row
write('design_comparison.csv',summ);write('steady_comparison.csv',comparison);write('dynamic_comparison.csv',dynamics)
start('01   /   Recommendation','Less fuel at sea level','Retain the 200 kW / 400 V and 400 kW / 800 V ratings. Both optimized models deliver 500 A at all 105 sampled full-load conditions per machine, from sea level to 20,000 ft at ISA −20°C through +20°C.')
for j,s in enumerate(summ):
    metric(154,j,f"TG{s['kW']}    −{s['old_sea_mean']-s['new_sea_mean']:.2f} kg/h",f"Sea-level mean fuel saving   /   {s['fuel_saving_pct']:.2f}%")
sub(263,'Original and selected designs at rated DC output')
rows=[]
for label,fn,fmt in [('Sea level, ISA  /  kg/h',lambda s:s[1]['fuel_kg_h'],'.2f'),('Sea level, ISA +20  /  kg/h',lambda s:s[4]['fuel_kg_h'],'.2f'),('Hot ceiling  /  kg/h',lambda s:s[-3]['fuel_kg_h'],'.2f'),('Sea level, ISA  /  efficiency %',lambda s:s[1]['eff_pct'],'.2f'),('Peak compressor  /  kW',lambda s:max(x['Pc_kW'] for x in s),'.1f'),('Peak turbine  /  kW',lambda s:max(x['Pt_kW'] for x in s),'.1f'),('Hot ceiling  /  T4 K',lambda s:s[-3]['T4_K'],'.0f')]:
    rows.append([label,*[format(fn(s[k]),fmt) for k in ks for s in (p0,p1)]])
rows.append(['Dry mass estimate  /  kg',*[f'{x:.1f}' for k in ks for x in mass[k]]])
table(278,['Full load','200 orig.','200 final','400 orig.','400 final'],rows,[187,83,83,83,83],23,10.7,[0,7])
sub(520,'The fuel result is stronger than the mass result')
para(544,'All 30 directly comparable full-load points consume less fuel. The mean uses equal time at ISA −20, ISA and ISA +20 at sea level. At 1,000 hours of that duty, modeled savings are about 1.95 tonnes for TG200 and 3.89 tonnes for TG400. Actual savings depend on the operating profile.')
para(621,'An airflow-based estimate suggests a dry mass reduction of 7.1 kg and 12.4 kg. The original power-only method predicts no change. Component drawings and a mass breakdown are needed before taking weight credit.')
note(704,'Decision  /  carry the selected cycles into detailed design','The larger exhaust and higher gas temperature need installation and thermal reviews. Keep the original mass allowance in the aircraft budget until the core, duct and support masses are verified.')
start('02   /   Design search','Choosing the compromise','A lower pressure ratio and a slower sea-level shaft schedule reduce the power circulated through the compressor. The optimization keeps the original efficiency maps, electrical ratings and hot-ceiling shaft speeds.')
table(149,['Design variable','Original','First search','Selected'],[
['Compressor pressure ratio','6.00','5.60','5.70'],['Compressor / net shaft power','1.15','1.00','1.04'],['Exhaust total / ambient pressure','1.040','1.030','1.024'],['Sea-level corrected speed fraction','0.94','0.90','0.90'],['Turbine design rim speed, m/s','694.2','699.6','697.6'],['Hot-ceiling T4, K','1,227','1,280','1,259']], [225,98,98,98],22,10.5,[2])
sub(337,'Which objective sets the answer?')
rows=[]
for k in ks:
    a=trade[k]
    for label,key in [('Lightest','dry_kg'),('Selected','score'),('Least sea fuel','sea_mean')]:
        x=min(a,key=lambda v:(v[key],v['score']))
        rows.append([str(k)+'  /  '+label,f"{x['PR']:.2f}",f"{x['split']:.2f}",f"{x['dry_kg']:.2f}",f"{x['sea_mean']:.2f}",f"{x['hot_kg_h']:.2f}"])
table(352,['kW  /  refined grid','PR','Split','Mass kg','Sea kg/h','Hot kg/h'],rows,[141,51,53,85,92,97],20,10.2,[1,4])
para(519,'The score uses 50% mean sea-level fuel, 35% estimated dry mass and 15% hot-ceiling fuel. Each term is divided by its original value. These weights reflect the requested sea-level emphasis. Only the selected design received full envelope verification in the refined search.')
para(594,'The initial grid screened 312 cycles per unit. Its winner increased hot-ceiling fuel by 0.16%. The second grid screened 336 cycles per unit, required lower estimated mass and no increase in hot-ceiling fuel, and reduced the nominal rim-speed ceiling to 697.8 m/s to reserve transient headroom.')
note(704,'Search boundaries','The refined search covered PR 5.55–6.20, six nearby splits, four exhaust ratios and four speed schedules. The design T4 screen is 1,290 K and exhaust area growth is limited to 25%. The result is grid-specific.')
start('03   /   Steady operation','Where the fuel savings occur','Both projects follow the same normalized maps. TG400 passes twice the air and consumes twice the fuel of TG200. The curves therefore show identical percentage savings at each temperature.')
sub(155,'Reduction in full-load fuel flow  /  %')
lines=[]
for j,(col,lab) in enumerate([(blue,'ISA −20°C'),(teal,'ISA'),(orange,'ISA +20°C')]):
    xx=261+102*j;line(xx,178,xx+16,178,col,2);text(xx+21,181,lab,10,'B',col)
    lines.append(([(x['ft']/1000,x['saving_pct']) for x in comparison if x['kW']==200 and x['load']==1 and x['delta_C']==20*(j-1)],col))
graph(67,197,480,115,lines,0,2.2,20,1)
text(548,345,'Pressure altitude  /  thousands of feet',9,'R',gray,'right')
sub(377,'Fuel flow at the same delivered power  /  kg per hour')
rows=[]
for j in [0,1,4,6,9,12,14,15,16,2,3]:
    u=p0[200][j];label=f"{u['ft']:,.0f} ft  /  {u['delta_C']:+.0f}°C"
    if u['load_frac']!=1:label=f"Sea ISA  /  {100*u['load_frac']:.0f}%"
    rows.append([label,*[f"{s[k][j]['fuel_kg_h']:.2f}" for k in ks for s in (p0,p1)],f"{comparison[j]['saving_pct']:.2f}"])
table(391,['Condition','200 orig.','200 final','400 orig.','400 final','Saved %'],rows,[134,76,76,76,76,81],21,10.4,[1,8,10])
para(664,'The final two rows hold scheduled speed while reducing load. The remaining rows use rated power. The full comparison file also includes hot-ceiling part-load points.',sz=10.4)
note(705,'Part-load benefit','At sea-level ISA and half load, specific fuel use falls from 775 to 734 g/kWh. This 5.3% reduction is larger than the 1.75% saving at full power. Mission fuel depends on time at each operating point.')
start('04   /   Mass and installation','How much weight could come out?','The estimated reduction depends on how core mass scales with design airflow. The same assumptions are applied to each original and optimized pair. There is no measured weight change.')
sub(158,'Sensitivity to the mass model  /  kg')
rows=[]
for j,k in enumerate(ks):
    z=read(Path('baseline',f'TG{k}','sizing.csv'))[0]
    flow=p1[k][-3]['air_kg_s']/p0[k][-3]['air_kg_s']
    calc=lambda e:1.15*(z['core_kg']*flow**e+k/6)
    rows.append([f'TG{k}',f"{mass[k][0]:.1f}",f"{summ[j]['original_method_kg']:.1f}",*[f'{calc(e):.1f}' for e in [.5,.8,1]]])
table(173,['Unit','Original','Power rule','Flow ^0.5','Flow ^0.8','Flow ^1.0'],rows,[76,80,99,88,88,88],23,10.6)
para(267,'The original study scales the core from net shaft power at the hot ceiling. That power stays fixed, so its formula gives no saving. To compare sizes, the search scales original core mass by the ratio of new to original hot-ceiling airflow raised to 0.8. The same 6 kW/kg electrical allocation and 15% integration allowance apply throughout.')
para(347,'Design airflow falls 6.17%. This suggests smaller flow passages, but the turbine diameter grows slightly. The original −30% to +40% mass uncertainty exceeds the estimated savings. Added exhaust or cooling mass could erase them.')
sub(423,'Installation and load trade-offs')
rows=[]
for lab,vals in [
 ('Design airflow  /  kg/s',[f"{s[k][-3]['air_kg_s']:.3f}" for k in ks for s in (p0,p1)]),
 ('Compressor diameter  /  mm',['220','216','311','305']),
 ('Turbine diameter  /  mm',['295','296','417','419']),
 ('Exhaust area  /  m²',[f"{x[t]:.4f}" for x in summ for t in ('old_exhaust_m2','new_exhaust_m2')]),
 ('Sea ISA speed  /  rpm',[f"{s[k][1]['rpm']:,.0f}" for k in ks for s in (p0,p1)]),
 ('Sea ISA torque  /  N·m',[f"{s[k][1]['torque_Nm']:.1f}" for k in ks for s in (p0,p1)]),
 ('Sea ISA line current  /  A',[f"{s[k][1]['line_A']:.1f}" for k in ks for s in (p0,p1)])]:rows.append([lab,*vals])
table(439,['Parameter','200 orig.','200 final','400 orig.','400 final'],rows,[187,83,83,83,83],23,10.4,[3,6])
para(649,'The exhaust grows 23.3% in area, about 11% in equivalent diameter. The lower pressure drop helps fuel use. A duct pressure loss above the selected assumption would reduce that benefit.',sz=10.5)
note(705,'Electrical limit  /  cold sea level','The AC line current reaches 584 A against the assumed 600 A limit. Retain the existing generator and converter rating for now. Check sustained cooling and cable losses before resizing.')
start('05   /   T-MATS reruns','Load recovery remains controlled','Native Simulink runs start at rated load, ramp to 90% from 1 to 2 s, hold for one second and return to rated power from 3 to 4 s. The final six seconds show recovery. Original runs are preserved references.')
def traceplot(name,key,convert):
    out=[]
    for root,col in [('baseline',gray),('final',teal)]:
        xs=read(Path(root,'TG200',name+'_2.5ms','trajectory.csv'))
        out.append(([(x['time_s'],convert(x[key],xs[0][key])) for x in xs[::5]],col))
    return out
text(38,159,'Sea level ISA  /  shaft speed deviation (%)',12,'B')
for j,(lab,col) in enumerate([('Original',gray),('Selected',teal)]):
    x=379+92*j;line(x,155,x+18,155,col,2);text(x+23,158,lab,10,'B',col)
graph(74,174,471,85,traceplot('sea','rpm',lambda v,b:100*(v/b-1)),-.3,.3,10,1)
text(38,307,'Hot ceiling  /  turbine inlet temperature (K)',12,'B')
graph(74,322,471,88,traceplot('hot','T4_K',lambda v,b:v),1100,1300,10)
text(546,443,'Elapsed time  /  s',9,'R',gray,'right')
rows=[]
for lab,key in [('Sea ISA −20','seacold'),('Sea ISA','sea'),('Sea ISA +20','seahot'),('20k ISA −20','cold'),('20k ISA +20','hot')]:
    key+='_2.5ms';orig=tr.get((200,'original',key));new=tr[200,'final',key]
    rows.append([lab,f"{orig['peak_T4']:.1f}" if orig else '—',f"{new['peak_T4']:.1f}",f"{new['peak_speed_pct']:.3f}",f"{new['peak_bus_pct']:.3f}",f"{new['rim_m_s']:.1f}"])
table(468,['Case','Old T4 K','New T4 K','|ΔN| %','|ΔV| %','Rim m/s'],rows,[124,77,81,76,75,86],21,10.4,[4])
para(617,'Both units have the same normalized traces to the precision shown. Speed, voltage and rim columns are selected-design peaks. Dashes identify additional tests without an archived baseline transient. Peak hot T4 rises 34 K to 1,282 K, leaving 68 K under the assumed limit.')
note(705,'Tightest mechanical screen','Peak rim speed reaches 698.9 m/s against a preliminary 700 m/s screen. The 1.1 m/s difference gives little tolerance for model errors. Confirm stress and overspeed requirements before freezing geometry.')
start('06   /   Audit','Verification and open items','The selected models retain fixed geometry at every operating point. The shaft schedule changes with inlet temperature and altitude. Ratings assume steady, static inlet conditions with zero customer bleed.')
sub(157,'Evidence by calculation method')
table(172,['Calculation','Count','Result'],[
['Full-load grid','210','105 per model. All meet rated load within map bounds.'],
['Matched steady cases','38','15 full and four part-load cases per machine.'],
['Selected native runs','14','Five conditions plus two half-step repeats per unit.'],
['Archived native comparisons','8','Four baseline trajectories per machine.'],
['Strict inlet tolerance','8 of 14','Six selected runs miss the inlet reconstruction check.']], [157,70,292],23,10)
para(337,'The dense grid uses 1,000 ft and 10°C increments. A Newton solver balances fixed component maps with T-MATS gas properties. A separate simplex solve at the 15 common full-load points reproduces fuel use within 0.0001 kg/h. These solvers share component data. Native runs exercise the dynamic plant.')
sub(423,'Numerical checks and limitations')
for idx,name in enumerate(['sea','hot']):
    a,b=[tr[200,'final',name+'_'+dt+'ms'] for dt in ['2.5','1.25']]
    text(38,449+idx*20,('Sea ISA' if idx==0 else 'Hot ceiling')+f"    /    half-step change in peak T4  {abs(a['peak_T4']-b['peak_T4']):.3f} K     •     speed deviation  {abs(a['peak_speed_pct']-b['peak_speed_pct']):.5f} pp",10.4,'B',teal)
para(497,'The strict inlet check compares reconstructed totals with the static table at zero Mach. The hot ceiling misses by 0.0082 K and 0.0050 kPa. Cold sea level misses by 0.0057 K and 0.0077 kPa. Limits are 0.0056 K and 0.0069 kPa. All six flags remain visible. Check the ambient inversion before tighter matching.')
para(577,'The shaft command uses the larger of 90% design rpm and the temperature-corrected schedule. Its corrected fraction rises linearly from 0.90 to 1.00 across the altitude range. Both models retain 79% compressor and 85% turbine design efficiency with surrogate maps. No hard power caps were supplied.')
para(651,'The simulated savings are small enough for real map or installation losses to reverse them. Verify core mass, exhaust loss, heat rejection, current capacity and measured fuel flow on hardware.',sz=10.5)
note(705,'Reproduction  /  TurboGen2','See README.md, design_comparison.csv, steady_comparison.csv and dynamic_comparison.csv. The baseline folder contains original data. The final folder holds the selected models, search grids and run evidence.')
pdf.save()
