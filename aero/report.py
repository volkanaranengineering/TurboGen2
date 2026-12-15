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
pdf=Canvas('TurboGen2_Aerodynamics.pdf',pagesize=(W,H));pdf.setTitle('TurboGen2 | Cooled turbine meanline design')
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
    text(38,34,'TURBOGEN2    /    TURBINE AERODYNAMICS',9,'B',teal)
    text(557,34,tag.upper(),9,'M',gray,'right');line(38,45,557,45)
    text(38,84,title,26,'B');para(109,lead)
    line(38,793,557,793);text(38,811,'T-MATS   /   16 DEC 2026      •      MEANLINE     /     AERO 01',8.5,'M',gray)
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


from meanline import read as raw
def rows(p):
 return [{a:float(b) if a not in ('row','case') else b for a,b in r.items()} for r in raw(p)]
cmp=[];dyn=[];loss=[];geo=[];therm=[]
for k in ks:
 d=Path('TG'+str(k));old=Path('../final')/d
 geo.append(rows(d/'rows.csv'));therm.append(rows(d/'thermal.csv'))
 loss.extend(dict(kW=k,**r) for r in read(d/'sensitivity.csv'))
 before=read(old/'envelope.csv');after=read(d/'envelope.csv')
 assert len(before)==len(after)==105
 for a,z in zip(before,after):
  assert a['valid']==z['valid']==1 and all(a[v]==z[v] for v in ['ft','delta_C'])
  cmp.append(dict(kW=k,ft=z['ft'],dT=z['delta_C'],prev=a['fuel_kg_h'],fuel=z['fuel_kg_h'],saving=100*(1-z['fuel_kg_h']/a['fuel_kg_h']),oldT=a['T4_K'],T=z['T4_K'],SFC=z['fuel_kg_h']*1000/k,eta=z['etaT'],PR=z['PRt'],N=z['T_Nc'],bleed=z['air_kg_s']*.055))
 for tag in ['0_-20_2.5ms','0_0_2.5ms','0_20_2.5ms','20000_-20_2.5ms','hot_2.5ms','hot_1.25ms']:
  f=d/tag;t=read(f/'trajectory.csv');c=read(f/'cooling.csv')
  checks=json.loads((f/'checks.json').read_text())
  assert all(v for n,v in checks.items() if n!='atmosphere') and len(c)==len(t)
  dyn.append(dict(kW=k,test=tag,peak_K=max(r['T4_K'] for r in t),speed_pct=max(abs(r['rpm']/t[0]['rpm']-1)*100 for r in t),bus_pct=max(abs(r['bus_V']/(2*k)-1)*100 for r in t),coolant_g_s=c[0]['cooling_kg_s']*1000,return_err_kg_s=max(abs(r['W5_kg_s']-r['W4_kg_s']-r['cooling_kg_s']) for r in c),atm=checks['atmosphere']))
write('comparison.csv',cmp);write('duty_summary.csv',dyn)
def rng(r,f):return min(a[f] for a in r),max(a[f] for a in r)
m=read('TG200/map.csv')
for r,fields in [(cmp,['saving','PR','N','T']),(m,['Wcorr_kg_s','eta','maxM']),(loss,['valid']),(dyn,['return_err_kg_s'])]:
 for f in fields:print(f,rng(r,f))
print('weak',sum(r['weak_K']>922 for r in therm[0][::6]))
for r in loss[:45]:
 if (r['ft'],r['delta_C']) in [(0,0),(20000,20)]:print(r['eta_drop'],r['fuel_kg_h'],r['T4_K'])
assert len(loss)==90 and all(r['valid'] for r in loss)
assert sum(not r['atm'] for r in dyn)==6
for k,r in zip(ks,therm):
 assert len(r)==630 and max(a['metal_K'] for a in r)<922
 a=read(f'TG{k}/map.csv')
 assert len(a)==312 and all(0<v['eta']<1 and v['maxM']<1 and abs(v['ratio']-v['PR'])<1e-4 for v in a)
 assert sum(v['valid'] for v in read(f'TG{k}/steady.csv'))==19
start('01   /   Findings','Cooled three-stage Inconel turbines','TG200 delivers 200 kW at 400 V DC and TG400 delivers 400 kW at 800 V DC in the matched cycle. Both reach rated output at all 105 sampled conditions per machine.')
metric(155,0,'9.77% less fuel','Sea level  •  ISA  •  nominal map')
metric(155,1,'11.21% less fuel','20,000 ft  •  ISA +20 °C  •  nominal map')
sub(267,'Rated electrical output  /  fuel in kg/h')
sel=[cmp[i] for i in (2,104,107,209)]
table(282,['Machine','Condition','Previous','Cooled','Change','T4 change'],[
 [f"TG{r['kW']}",'Sea level ISA' if not r['ft'] else '20,000 ft +20',f"{r['prev']:.2f}",f"{r['fuel']:.2f}",f"−{r['saving']:.2f}%",f"{r['T']-r['oldT']:+.1f} K"] for r in sel],[80,106,82,80,80,91],25,10.7,(1,3))
para(431,'The comparison uses the previous optimized cycle in final/ with its surrogate turbine map and cooling disabled. The new model changes both turbine performance and bleed. The comparison cannot isolate a benefit from cooling alone.')
sub(500,'How much of the saving is credible?')
para(525,'The three-stage meanline predicts 91.05% effective turbine efficiency at the hot ceiling. The assumed losses have no rig calibration. Subtracting six efficiency points raises TG200 sea-level fuel to 107.27 kg/h, slightly above the previous 106.60 kg/h. TG400 shows the same reversal.')
para(598,'At the hot ceiling the first vane reaches an estimated 887 K with nominal cooling and 990 K with weaker cooling. Both rotors and vanes need local heat-transfer analysis before selection of a blade manufacturing process or a life limit.')
note(698,'Recommendation','Carry both flow paths into cascade and cooling tests. Retain the previous sea-level fuel budget for planning until the new map and coolant distribution have been measured.')
start('02   /   Geometry','A common flow path at two scales','At twice the mass flow, TG400 uses dimensions scaled by √2 and speed divided by √2. This keeps the mean blade speed, velocity triangles and nominal Mach numbers equal.')
table(153,['Reference parameter','TG200','TG400'],[
 ['Shaft speed, rpm','45,000','31,820'],['Mean diameter, mm','170.94','241.75'],['Axial chord, vane / rotor, mm','20 / 22','28.28 / 31.11'],['Pitch, vane / rotor, mm','15.79 / 17.32','22.34 / 24.50'],['Gross turbine work rate, kW','447.43','894.86'],['Corrected flow, kg/s','0.86793','1.73587']],[249,135,135],21)
sub(333,'Annulus development  /  mean radius held constant')
for j,g in enumerate(geo):
 x=43+266*j;mid=424
 for i,r in enumerate(g):
  a=x+i*41;h=r['span_mm']*.79
  rect(a,mid-h,32,h*2,teal if i%2 else blue)
  text(a+16,mid+3,r['row'],9,'B',white,'center')
  if i: 
   for sign in (-1,1):line(a-9,mid+sign*g[i-1]['span_mm']*.79,a,mid+sign*h,ink)
 text(x,361,f'TG{ks[j]}   /   axial spacing schematic',10,'B',gray)

table(505,['Row','Count','Span 200','Span 400','In °','Out °','Mach','Loss Y'],[
 [a['row'],int(a['count']),f"{a['span_mm']:.2f}",f"{b['span_mm']:.2f}",f"{a['entry_deg']:.1f}",f"{a['exit_deg']:.1f}",f"{a['Mach']:.3f}",f"{a['Y']:.3f}"] for a,b in zip(*geo)],[58,58,78,78,60,60,62,65],21,10)
para(675,'Spans are in mm. Angles are measured from axial in the stationary vane frame and rotating blade frame. Positive swirl follows rotation. Mach numbers refer to row exits.')
para(731,'The new TG200 rotor spans replace the mechanical layout estimates of 25.4, 39.6 and 61.1 mm. Recheck rotor stress, axial gaps, blade modes and mass before updating hardware drawings.',sz=10.5)
start('03   /   Aerodynamics','Stage work and velocity triangles','The inverse design holds the earlier hot-ceiling pressure ratio of 5.2903 and gross turbine work. Iteration on loading and inlet temperature gives 1,223.65 K at 255.00 kPa before cycle rematching.')
sub(165,'First rotor  /  velocities in m/s')
r=geo[0][1]
for j,ct in enumerate([r['Ctheta_in'],r['Ctheta_out']]):
 x=80+j*263;y=365;u=402.77;s=.36
 text(x-40,195,['Inlet after coolant mixing','Exit'][j],11,'B',gray)
 for a,b,d,e,col in [(0,0,0,u,orange),(0,u,205,ct,blue),(0,0,205,ct,teal)]:
  line(x+a*s,y-b*s,x+d*s,y-e*s,col,2)
  ang=math.atan2(e-b,d-a)
  for z in (-.45,.45):line(x+d*s,y-e*s,x+d*s-7*math.cos(ang+z),y-e*s+7*math.sin(ang+z),col,1.6)
 for l,(val,col) in enumerate([(f'U    {u:.1f}',orange),(f'Cθ   {ct:.1f}',teal),(f'Wθ  {ct-u:.1f}',blue),(f'Cx   205.0',gray)]):text(x+97,248+l*23,val,10,'M',col)
table(393,['Rotor','Pt out, kPa','Tt out, K','Work, kJ/kg','TG200 kW','TG400 kW'],[
 [a['row'],*[f'{a[v]:.2f}' for v in ('Pout_kPa','Tout_K','work_kJ_kg','power_kW')],f"{b['power_kW']:.2f}"] for a,b in zip(geo[0][1::2],geo[1][1::2])],[62,90,90,97,90,90],24)
sub(526,'Design closure')
para(551,'Each rotor extracts U times the reduction in absolute swirl. Mean speed is 402.77 m/s, stage loading is 0.878 and axial velocity divided by U is 0.509. Each stator sets exit swirl to U × (1 + loading) / 2. Coolant enters with zero swirl. Mass addition increases work rate through successive stages.')
para(622,'The solver uses 94% open annulus area and a constant gas heat capacity of 1,155 J/kg K with R = 287 J/kg K. It conserves relative total enthalpy through each adiabatic rotor after mixing. The cycle subsequently evaluates gas properties with T-MATS.')
note(703,'Geometry limits','The rows specify flow angles. Profile camber, deviation, throat area, endwall contours and radial equilibrium remain open. Repeated 34 / 31 counts need a forced-response review.')
start('04   /   Maps','Fixed-geometry turbine maps','Each machine has 312 solved nodes. The curves show four of 13 corrected speeds. The dots trace the rated ISA operating line from sea level to 20,000 ft.')
colors=[(0.85,orange),(.95,blue),(1.,teal),(1.15,ink)]
for i,(s,c) in enumerate(colors):
 x=46+105*i;line(x,160,x+18,160,c,2);text(x+24,163,f'{s:.0%} speed',9,'B',c)
for j,(key,title,lo,hi) in enumerate([('Wcorr_kg_s','Corrected flow, kg/s   •   TG200 scale   /   multiply by two for TG400',.84,.87),('eta','Effective total-to-total efficiency, %   •   both machines',74,92)]):
 y=218+211*j;sub(y-21,title)
 def X(a):return 80+456*(a-2.875)/2.875
 def Y(v):return y+125*(hi-v)/(hi-lo)
 for q in range(4):
  v=lo+(hi-lo)*q/3;line(80,Y(v),536,Y(v));text(72,Y(v)+3,f'{v:g}',9,'R',gray,'right')
 for a in [3,3.5,4,4.5,5,5.5,5.75]:text(X(a),y+139,a,9,'R',gray,'center')
 for s,c in colors:
  pts=[(X(a['ratio']),Y(a[key]*(100 if j else 1))) for a in m if abs(a['speed']-s)<1e-5]
  assert len(pts)==24
  for a,b in zip(pts,pts[1:]):line(*a,*b,c,1.5)
 for a in cmp[2:105:5]:
  def interp(s):
   rr=[r for r in m if abs(r['speed']-s)<1e-5]
   n=(a['PR']-2.875)*8;i=int(n)
   return rr[i][key]*(1-n+i)+rr[i+1][key]*(n-i)
  t=a['N']*40;i=int(t);v=interp(i/40)*(1-t+i)+interp((i+1)/40)*(t-i)
  pdf.setFillColor(HexColor('#D68217'));pdf.circle(X(a['PR']),H-Y(v*(100 if j else 1)),1.9,fill=1,stroke=0)
 text(308,y+155,'Total pressure ratio  P4 / P5',9,'B',gray,'center')
para(620,'At each speed the solver varies mass flow to match pressure ratio with fixed exit angles and areas. The rated grid occupies 97.54–103.18% corrected speed and ratios of 4.175–5.369. Maximum row exit Mach is 0.861 over the entire map.')
note(696,'Use only inside the solved range','The table spans 85–115% speed and pressure ratios 2.875–5.750. No start, windmill or transonic branch was computed. A subsonic exit does not rule out local throat choking.')
start('05   /   Cooling','Bleed allocation and metal temperature','At 20,000 ft and ISA +20 °C the compressor supplies 485 K air. The cycle diverts 5.5% of inlet air, or 57.2 g/s for TG200 and 114.3 g/s for TG400. Each row receives its share before expansion.')
sub(161,'Hot ceiling  /  row-average temperatures in kelvin')
table(175,['Row','Air %','g/s 200','g/s 400','Gas','Strong','Nominal','Weak'],[
 [a['row'],f'{s:.1f}',f"{a['flow_kg_s']*1000:.2f}",f"{b['flow_kg_s']*1000:.2f}",*[f'{a[v]:.0f}' for v in ('gas_K','strong_K','metal_K','weak_K')]] for a,b,s in zip(therm[0][-6:],therm[1][-6:],[1.3,1.5,.8,1,.4,.5])],[48,52,69,69,65,70,79,67],22,10,(0,1))
para(354,'Gas temperature uses the incoming local total state in the row frame. All 105 nominal states per unit stay below the 922 K screening reference. With weak cooling, V1 exceeds it at 21 states per unit. R1 and V2 also exceed it at the hot ceiling.')
sub(422,'Heat balance and sensitivity')
para(447,'The metal estimate balances gas heating H(Taw − Tm) against coolant removal C(Tm − T3). Film reduces incoming gas temperature toward T3 by the specified effectiveness. H equals Stanton number × mass flux × gas heat capacity × wetted area. Area is 2.5 times count × axial chord × span. C equals utilization × coolant flow × 1,030 J/kg K.')
table(516,['Assumption','Strong','Nominal','Weak'],[['Stanton number','0.002','0.003','0.004'],['Film effectiveness','0.35','0.25','0.15'],['Coolant utilization','0.75','0.65','0.55']],[219,100,100,100],21)
para(625,'At nominal conductance, V1 needs at least 0.185 film effectiveness to meet the screen. Heat transfer is a steady post-process. The model omits hot streaks, conduction gradients, radiation, local leading-edge loads and centrifugal pumping.')
note(702,'Inconel 718 material decision','922 K corresponds approximately to 1,200 °F, a published tensile test temperature. It is a comparison point only. Stress, creep life, oxidation and fatigue still govern allowable metal temperature.')
start('06   /   Matched cycle','Rated fuel over the flight envelope','The steady matching solver uses the T-MATS property routines and component maps. It solves 21 altitudes at 1,000 ft intervals and five ISA offsets at 10 °C intervals per unit. Selected results appear below.')
table(156,['ft','ISA °C','200 old','200 new','400 old','400 new','Saved','T4 K'],[
 [f"{a['ft']:,.0f}",f"{a['dT']:+.0f}",*[f"{r[v]:.2f}" for r in (a,b) for v in ('prev','fuel')],f"{a['saving']:.2f}%",f"{a['T']:.0f}"] for a,b in zip(cmp,cmp[105:]) if a['ft']%5000==0 and a['dT']%20==0],[67,55,66,69,66,69,68,59],21,10,(1,14))
para(516,'Fuel is in kg/h. T4 is the new combustor exit temperature before coolant return. Both sizes have the same specific performance because the cycle, losses and electrical scaling are similar.')
sub(576,'Specific fuel consumption at the DC terminals')
table(590,['Condition','Old g/kWh','New g/kWh','Old T4, K','New T4, K'],[[name,f"{a['prev']*5:.1f}",f"{a['SFC']:.1f}",f"{a['oldT']:.1f}",f"{a['T']:.1f}"] for name,a in zip(['Sea level ISA','20,000 ft ISA +20'],sel)],[143,94,94,94,94],23)
para(686,'Hot-ceiling electrical efficiency rises from 20.63% to 23.24% on the model fuel basis. TG200 matches 447.32 kW of turbine power against 228.00 kW of compressor demand, 218.00 kW of generator shaft demand and approximately 1.33 kW of other shaft losses.')
para(751,'The solver retains the previous compressor, exhaust, shaft speed schedule and electrical model. No measured compressor surge margin is available.',sz=10)
start('07   /   Native T-MATS','Load rejection and recovery','Each Simulink run lasts 10 seconds. Demand ramps from 100% to 90% between 1 and 2 s, then returns to rated output between 3 and 4 s. The previous three-stage mechanical inertia is held fixed.')
table(151,['Condition','Peak K 200','Peak K 400','Speed % 200','Speed % 400'],[
 [name,*[f"{r['peak_K']:.2f}" for r in (a,b)],*[f"{r['speed_pct']:.4f}" for r in (a,b)]] for name,a,b in zip(['Sea −20','Sea ISA','Sea +20','20,000 ft −20','20,000 ft +20','Hot, half step'],dyn,dyn[6:])],[143,90,90,98,98],22,10,(4,))
sub(345,'Hot ceiling  /  shaft speed deviation (%)')
for j,k in enumerate(ks):
 t=read(f'TG{k}/hot_2.5ms/trajectory.csv')
 text(77+251*j,374,'TG'+str(k),10,'B',teal)
 graph(77+251*j,392,211,95,[([(a['time_s'],100*(a['rpm']/t[0]['rpm']-1)) for a in t],teal)],-.2,.2,10,1)
 text(182+251*j,516,'Time, s',9,'B',gray,'center')
para(546,'With the earlier map and the same inertia, hot peaks were 1,271.58 / 1,275.20 K and maximum speed deviations were 0.1900 / 0.1998% for TG200 / TG400. Halving the new 2.5 ms step changes peak T4 by less than 0.06 K.')
para(611,'All 12 simulations recovered rated output and stayed inside both maps. Bus deviations were below 0.042%. Native compressor bleed and turbine return closed to within 0.000001 kg/s. The tests impose no finite component power caps.')
note(700,'Six atmosphere checks exceeded the existing tolerance','At both hot-ceiling steps and cold sea level, the native inlet differs from the steady target by up to 0.0082 K and 0.0077 kPa. The original flags remain in checks.json for each machine.')
start('08   /   Uncertainty','Loss sensitivity and cooling supply','The sensitivity runs subtract three or six absolute efficiency points at every map node while holding corrected capacity fixed. All 90 steady matches meet the map, residual and T4 criteria.')
table(153,['Condition','Penalty','TG200 kg/h','TG400 kg/h','Saved','T4 K'],[
 [name,f'{3*i} pts',f"{a['fuel_kg_h']:.2f}",f"{b['fuel_kg_h']:.2f}",f"{100*(1-a['fuel_kg_h']/c['prev']):+.2f}%",f"{a['T4_K']:.0f}"] for name,n,c in [('Sea ISA',1,sel[0]),('20,000 ft +20',14,sel[1])] for i in range(3) for a,b in [(loss[n+15*i],loss[n+15*i+45])]] ,[115,73,93,93,78,67],23,10,(2,5))
para(339,'The loss range tests the fuel conclusion. It does not bound all uncertainty. Lower efficiency also increases gas temperature and may require more coolant, which would change capacity and work.')
sub(405,'Equivalent metering area at the hot ceiling')
table(420,['Row','Exit static, bar','TG200 mm²','TG400 mm²','V1–R3 heat, W¹'],[
 [a['row'],f"{a['static_bar']:.3f}",f"{a['meter_mm2']:.1f}",f"{b['meter_mm2']:.1f}",f"{a['heat_W']:.0f}"] for a,b in zip(therm[0][-6:],therm[1][-6:])],[65,119,105,105,125],21)
para(591,'¹ Heat absorbed per TG200 row. TG400 values double. The ideal nozzle estimate uses 2.594 bar absolute feed pressure (98% of compressor discharge), a 0.70 discharge coefficient and a sonic flow limit. Areas sum all openings for each row.')
para(661,'The assumed supply is only about 2.1% above the combustor outlet total pressure. Exit static pressure understates leading-edge back pressure. A fixed set of holes may not deliver the requested split across the envelope.')
para(732,'Resolve rotating seals, feed passages, pressure loss and local film coverage before freezing the 5.5% schedule. No coating credit was taken.',sz=10.5)
start('09   /   Reproduction','Model boundaries and evidence','The archive preserves the earlier optimized cycle in final/ and the mechanical study in mechanical/. The new aero/ directory contains both cooled projects and the calculations behind this report.')
sub(161,'Map construction')
para(186,'Row loss Y equals 0.068 for vanes or 0.089 for rotors, plus 0.035 times axial chord/span. Rotors add 0.55 times clearance/span, with 0.35 mm clearance for TG200 and 0.495 mm for TG400. Off-design incidence adds 0.85 sin²(i). Local total pressure loss equals Y times exit dynamic pressure. Each injection also removes 0.30 times the local coolant mass fraction from total pressure.')
para(279,'Corrected speed is N / √θ divided by its reference value (21,837 / 15,441 rpm). Corrected flow is total returned gas flow × √θ / δ. Here θ = T4 / 288.15 K and δ = P4 / 101.325 kPa. Effective efficiency divides summed Euler power by ideal expansion power using the fully mixed inlet enthalpy.')
sub(364,'Transfer to the cycle')
para(389,'The six-row calculation stages injection. The native T-MATS turbine uses one inlet return and the effective work map. The map uses reference coolant temperature and fuel fraction. Replaying all matched states with actual values gives maximum differences of 0.063% in capacity and 0.038 efficiency points, rounded up. This checks interpolation and scaling within the model.')
para(477,'The peak absolute incidence in the rated replay is 13.94°. Validate turning, loss and clearance sensitivity with a throughflow or CFD solution and a rig map. Check the coolant network and metal life before accepting sustained hot operation.')
sub(555,'Method references')
for j,(label,url) in enumerate([
 ('NASA  •  Turbine cooling and mixing analysis, 1971','https://ntrs.nasa.gov/api/citations/19710013092/downloads/19710013092.pdf'),
 ('NASA  •  OTAC overview and meanline methods, 2024','https://ntrs.nasa.gov/api/citations/20240002774/downloads/OTAC_overview2024_002_Jones.pdf'),
 ('Special Metals  •  INCONEL alloy 718, Table 22','https://www.specialmetals.com/documents/technical-bulletins/inconel/inconel-alloy-718.pdf')]):
 y=582+j*23;text(38,y,label,11,'B',blue);pdf.linkURL(url,(38,H-y-3,490,H-y+12))
para(658,'These references give method and material context. The selected loss, heat-transfer and mixing coefficients are engineering assumptions for this study.',sz=10.5)
note(704,'Calculation trail','Use aero/README.md for the run order. Each machine includes rows.csv, map.csv, thermal.csv, steady.csv, envelope.csv, sensitivity.csv and six native trajectory folders.')
pdf.save()

