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
pdf=Canvas('TurboGen2_Compressors.pdf',pagesize=(W,H));pdf.setTitle('TurboGen2 | Matched compressor study')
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
    text(38,34,'TURBOGEN2    /    COMPRESSOR DESIGN',9,'B',teal)
    text(557,34,tag.upper(),9,'M',gray,'right');line(38,45,557,45)
    text(38,84,title,26,'B');para(109,lead)
    line(38,793,557,793);text(38,811,'T-MATS   /   16 DEC 2026      •      MEANLINE     /     COMP 01',8.5,'M',gray)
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



from hashlib import sha256
allpts=read('comparison.csv');g=read('TG200/envelope.csv');st=read('TG200/stations.csv')
assert len(allpts)==210
for k in ks:
 d=Path(f'TG{k}');a=read(d/'compressor.csv')
 assert len(a)==252 and (d/'map.csv').read_bytes()==(Path('../aero')/d/'map.csv').read_bytes()
 assert all(x['Wc']<y['Wc'] and x['PR']>y['PR'] for x,y in zip(a,a[1:]) if x['speed']==y['speed'])
 assert sum(x['valid'] for x in read(d/'steady.csv'))==19
 assert sum(x['valid'] for x in read(d/'sensitivity.csv'))==60
m=read('TG200/compressor.csv')
start('01   /   Decision','Titanium compressor and turbine match','Both single-stage centrifugal compressors match the cooled three-stage turbines at rated output across the sampled envelope. The earlier fuel predictions change by less than 0.30%.')
metric(153,0,'+0.29% fuel','Sea level ISA   /   both ratings')
metric(153,1,'+0.04% fuel','20,000 ft ISA +20 °C   /   both ratings')
sub(269,'Fuel at the DC terminals  /  kg per hour')
table(286,['Unit','Condition','Previous','Matched','Change','DC kW'],[
 [f"TG{r['kW']}",'Sea level ISA' if not r['ft'] else '20,000 ft +20',f"{r['prev']:.3f}",f"{r['now']:.3f}",f"{r['change']:+.3f}%",r['kW']] for r in [allpts[i] for i in (2,104,107,209)]],[73,110,88,88,90,70],25,10.5,(1,3))
para(438,'The previous aero/ projects used scaled compressor maps. This revision replaces those maps with an impeller and diffuser calculation. The cooled turbine tables are byte-identical. The speed schedule, PMA, bus voltages, exhaust and 5.5% cooling fraction remain fixed.')
sub(521,'What changed in the cycle')
para(547,'At sea level ISA the TG200 compressor absorbs 360.98 kW, down from 381.88 kW. Reduced airflow and pressure ratio raise combustor exit temperature by 15.0 K. At the hot ceiling the compressor absorbs 233.06 kW, up from 228.00 kW, and the combustor exit runs 5.3 K cooler.')
para(629,'The nominal fuel difference is smaller than the response to plausible changes in slip and diffuser loss. Treat these two fuel estimates as effectively equivalent for preliminary planning.')
note(700,'Development priority','Retain the current diameters for a transonic impeller and diffuser study. Confirm choke, surge and pressure recovery experimentally before setting a control limit or promising continuous rated power.')
start('02   /   Titanium impellers','One centrifugal stage per machine','The impeller and diffuser outside diameters follow mechanical layout B. The proposed Ti-6Al-4V impellers use 15 full blades with 15 splitters, zero inlet swirl and 10° backsweep from radial.')
table(150,['Dimension or duty','TG200','TG400'],[
 ['Hot-ceiling shaft speed, rpm','45,000','31,820'],['Impeller OD, mm','215.87','305.28'],['Inducer hub / shroud, mm','50.00 / 140.87','70.71 / 199.21'],['Exit width / running gap, mm','9.00 / 0.30','12.73 / 0.42'],['Vaneless diffuser OD, mm','345.39','488.45'],['Hot-ceiling air, kg/s','1.0515','2.1029'],['Hot-ceiling tip speed, m/s','508.62','508.62']],[239,140,140],22)
sub(359,'Meanline velocities at rated load  /  m/s')
table(375,['Station','Meridional','Swirl','Mach','Angle'],[
 ['Eye tip, relative','151.4','−331.9','1.135','−65.5°'],['Impeller exit, relative','152.3','−72.6','0.430','−25.5°'],['Impeller exit, absolute','152.3','436.0','1.177','70.7°'],['Diffuser exit, absolute','72.8','272.5','0.664','75.0°']],[177,99,83,80,80],23)
para(517,'At 20,000 ft ISA +20 °C, both units have the same velocity triangles by similarity. Flow angles are measured from the meridional direction. The relative inlet angle varies from −37.9° at the hub to −65.5° at the shroud. Slip changes the exit flow angle relative to the blade metal.')
para(601,'The diffuser holds width constant to 1.60 times impeller diameter. Conserving angular momentum and solving continuity with the assumed total loss gives a static pressure rise from 135.2 to 198.8 kPa at the hot ceiling.')
note(700,'Mechanical interface','Blade count is a layout choice. The slip model is independent of count. Confirm clearance growth, blade stress, splitter position, inducer throat area and overspeed before freezing either rotor.')
start('03   /   Performance maps','Corrected speed lines and rated points','Each map contains 12 speed lines and 21 flow positions. The plots use the TG200 flow scale. Multiply corrected flow by two for TG400. Gold markers show the ISA operating line.')
for j,(field,lo,hi,label) in enumerate([('PR',3,7.2,'Stage total pressure ratio'),('eta',70,80,'Total-to-total efficiency, %')]):
 top=217+218*j;sub(top-22,label)
 def X(x):return 75+(x-1.55)*460/1.17
 def Y(y):return top+130*(hi-y)/(hi-lo)
 for i in range(5):
  v=lo+(hi-lo)*i/4;line(75,Y(v),535,Y(v));text(68,Y(v)+3,f'{v:g}',9,'R',gray,'right')
 for x in [1.6,1.8,2,2.2,2.4,2.6]:text(X(x),top+144,x,9,'R',gray,'center')
 for i,(s,c) in enumerate(zip([.84,.90,.96,1.,1.06],[gray,blue,teal,ink,orange])):
  if not j:
   xx=40+i*100;line(xx,157,xx+21,157,c,2);text(xx+27,160,f'{s:.0%}',10,'B',c)
  pts=[(X(r['Wc']),Y(r[field]*(100 if j else 1))) for r in m if r['speed']==s]
  for a,b in zip(pts,pts[1:]):line(*a,*b,c,1.6)
 for r,t in zip(g[2::5],st[2::5]):
  pdf.setFillColor(HexColor('#E1A029'));pdf.circle(X(t['Wc']),H-Y(r['etaC']*100 if j else r['PRc']),2,fill=1,stroke=0)
 text(305,top+161,'Corrected inlet flow, kg/s',10,'B',gray,'center')
para(632,'The assumed low and high flow edges bracket the rated points. The smallest distances relative to the low edge and operating flow respectively are 8.36% and 14.00%. These are numerical map distances only.')
note(702,'Stability remains unverified','The auxiliary T-MATS surge-pressure lookup runs beyond the supplied low-flow line at altitude. Ignore its surge output. Independent checks use compressor speed and pressure ratio on the main map.')
start('04   /   Flight envelope','Steady operation through 20,000 ft','The matched cycle was solved at zero flight Mach, every 1,000 ft and every 10 °C from ISA −20 to +20 °C. All 210 rated matches and eight additional part-load trims converged.')
table(150,['ft','ISA °C','PRc','ηc %','PRt','T4 K','200 kg/h','400 kg/h','Δ fuel'],[
 [f"{r['ft']:,.0f}",f"{r['delta_C']:+.0f}",f"{r['PRc']:.3f}",f"{100*r['etaC']:.2f}",f"{r['PRt']:.3f}",f"{r['T4_K']:.0f}",f"{r['fuel_kg_h']:.2f}",f"{allpts[i+105]['now']:.2f}",f"{allpts[i]['change']:+.2f}%"] for i,r in enumerate(g) if not r['ft']%5000 and not r['delta_C']%20],[61,48,51,52,50,49,72,72,64],21,9.6,(1,14))
para(509,'PRc and PRt are total pressure ratios across the compressor and turbine. Fuel change is relative to the previous cooled turbine study at equal DC output. Specific fuel consumption is 482.32 g/kWh at sea level ISA and 362.14 g/kWh at the hot ceiling.')
sub(580,'Part-load trims  /  fuel in kg/h')
table(595,['Condition','TG200 at 75%','TG200 at 50%','TG400 at 75%','TG400 at 50%'],[['Sea ISA','82.66','70.58','165.32','141.15'],['20,000 ft +20','59.29','48.30','118.58','96.59']],[119,100,100,100,100],23)
para(694,'Hot-ceiling TG200 power balance closes at 452.39 kW turbine output, 233.06 kW compressor absorption, 218.00 kW generator shaft demand and 1.33 kW other losses. TG400 doubles these values. Both retain the earlier staged-rotor inertia.')
start('05   /   Sensitivity','Diffuser loss matters more than slip here','The steady solver rematched four compressor maps at 15 rated conditions per machine. All 120 cases met the numerical matching, map and 1,350 K combustor exit checks.')
z=read('TG200/sensitivity.csv');z4=read('TG400/sensitivity.csv')
table(154,['Condition','Map','PRc','ηc %','T4 K','200 kg/h','400 kg/h'],[
 [label,name,f"{z[i]['PRc']:.3f}",f"{z[i]['etaC']*100:.2f}",f"{z[i]['T4_K']:.1f}",f"{z[i]['fuel_kg_h']:.2f}",f"{z4[i]['fuel_kg_h']:.2f}"] for label,n in [('Sea ISA',1),('20k ft +20',14)] for j,name in enumerate(['Nominal','Slip 0.89','Slip 0.93','Higher loss']) for i in [n+j*15]],[84,88,58,60,65,82,82],23,10,(0,4))
para(390,'At constant geometry the assumed slip coefficient ranges from 0.89 to 0.93 around 0.91. The high-loss case raises the diffuser loss coefficient from 0.214 to 0.264 with nominal slip. TG200 then needs 2.37 kg/h more fuel at sea level and runs 53.9 K hotter at the hot ceiling.')
sub(482,'Consequences for blade cooling')
para(510,'At 20,000 ft ISA +20 °C the compressor sends 0.0578 / 0.1157 kg/s of air at 487.6 K to the two turbines. T-MATS returns all bleed at the aggregate turbine inlet. The separate six-row replay uses the previous staged split of 1.3 / 1.5 / 0.8 / 1.0 / 0.4 / 0.5% of compressor flow.')
para(594,'Across the nominal matched grid the highest estimated row-average metal temperature falls from 887.1 to 885.2 K. The weaker heat-transfer case reaches 986.9 K, above the previous 922 K screening reference. That reference is a comparison temperature only.')
note(700,'Decision boundary','No physical surge line, efficiency guarantee or blade life follows from these results. The high-loss variant changes the gas path only. Its cooling network and metal temperatures need separate evaluation.')
duties=[];labels=['Sea −20','Sea ISA','Sea +20','20k ft −20','20k ft +20','Hot half step']
for k in ks:
 for tag in ['0_-20_2.5ms','0_0_2.5ms','0_20_2.5ms','20000_-20_2.5ms','hot_2.5ms','hot_1.25ms']:
  d=Path(f'TG{k}')/tag
  flags=json.loads((d/'checks.json').read_text())
  assert all(v for key,v in flags.items() if key!='atmosphere')
  t=read(d/'trajectory.csv');old=read(Path('../aero')/d/'trajectory.csv')
  def peak(t):return max(r['T4_K'] for r in t)
  def dev(t):return 100*max(abs(r['rpm']/t[0]['rpm']-1) for r in t)
  duties.append(dict(kW=k,test=tag,previous_K=peak(old),peak_K=peak(t),old_speed_pct=dev(old),speed_pct=dev(t),bus_pct=100*max(abs(r['bus_V']/(2*k)-1) for r in t),atm=flags['atmosphere']))
write('duty.csv',duties)
start('06   /   Native T-MATS','Electrical load ramps and recovery','Six 10-second Simulink runs per machine used the matched maps. The power request falls to 90% over seconds 1–2 and returns to 100% over seconds 3–4. The standard step is 2.5 ms.')
table(152,['Condition','Old 200 K','New 200 K','Old 400 K','New 400 K','ΔN 200 %','ΔN 400 %'],[
 [n,*[f"{a[v]:.2f}" for a in pair for v in ('previous_K','peak_K')],*[f"{a['speed_pct']:.3f}" for a in pair]] for n,*pair in zip(labels,duties,duties[6:])],[99,69,73,69,73,68,68],23,9.5,(4,))
para(338,'Temperatures are peak combustor exit values. ΔN is the largest absolute shaft speed excursion from initial speed. The last row repeats the hot ceiling with a 1.25 ms time step.')
sub(407,'Hot ceiling  /  deviation from initial speed (%)')
for j,k in enumerate(ks):
 d=Path(f'TG{k}/hot_2.5ms/trajectory.csv')
 curves=[]
 for f,c in [(Path('../aero')/d,orange),(d,teal)]:
  t=read(f);curves.append(([(a['time_s'],100*(a['rpm']/t[0]['rpm']-1)) for a in t],c))
 text(75+250*j,435,f'TG{k}',10,'B',gray)
 graph(77+250*j,449,211,102,curves,-.25,.25,10,2)
 text(182+250*j,581,'Time, s',9,'B',gray,'center')
text(190,604,'Previous compressor',10,'B',orange);text(325,604,'New compressor',10,'B',teal)
para(633,f"All runs recovered rated power and closed coolant flow. Maximum bus deviation was {max(a['bus_pct'] for a in duties):.3f}%. The power-cap check has infinite bounds. No compressor mechanical limit was tested.")
note(702,'Atmosphere discrepancy','Six inlet checks retained the earlier small offsets at cold sea level and the two hot-ceiling steps per machine. The native atmosphere and steady interpolation differ by up to 0.0082 K and 0.0077 kPa.')
start('07   /   Method','From impeller work to the matched cycle','The model solves an adiabatic meanline at reference conditions of 288.15 K and 101.325 kPa. It uses ideal air with γ = 1.4 and cp = 1,004.5 J/kg K. T-MATS evaluates cycle gas properties independently.')
sub(166,'Corrected coordinates and continuity')
para(191,'Normalize inlet temperature and pressure to the reference values to obtain θ and δ. Corrected speed is N / √θ, divided by 46,612 or 32,960 rpm for the speed fraction s. Corrected flow equals inlet flow × √θ / δ. The central line uses 2.18s or 4.36s kg/s. Flow multiplier q ranges from 0.88 to 1.155.')
para(273,'At zero inlet swirl the solver finds the subsonic axial velocity from compressible continuity using 94% open eye area. It iterates impeller exit density and meridional velocity Cm with 92% open area. The diffuser has 96% open area. The inlet air model omits flight ram recovery.')
sub(361,'Work and loss assumptions')
para(387,'With tip speed U, exit swirl equals 0.91U − Cm tan(10°). Euler work H equals U times exit swirl. Impeller loss divided by U² equals 0.080 + 0.32 gap/width + A(q − 1)² + 0.20 max(Mrel − 1, 0)². A is 0.18 below central flow and 1.30 above. Diffuser loss is 0.214 times absolute exit kinetic energy.')
para(474,'Stage efficiency equals (H − losses) / H. Pressure ratio equals [1 + (H − losses)/(cp T)] raised to 3.5. These preliminary coefficients were selected near the earlier duty. Relative tip Mach reaches 1.135 and absolute exit Mach reaches 1.177. No shock system or passage throat is resolved.')
sub(560,'Numerical checks and files')
para(585,'Fixed-speed matching solves compressor flow position, exhaust pressure and fuel to close turbine flow, nozzle flow and shaft power. Direct meanline replay differs from the interpolated cycle by at most 0.041% in pressure ratio and 0.015 efficiency points. See stations.csv and envelope.csv.')
text(38,659,'Method context   /   NASA • Galvas, centrifugal compressor off-design prediction',10.8,'B',blue)
pdf.linkURL('https://ntrs.nasa.gov/api/citations/19740001912/downloads/19740001912.pdf',(38,H-664,545,H-645))
note(699,'Reproduction','The NASA reference provides context. Loss coefficients are study assumptions. See compressor/README.md for the calculation order, matched Simulink files and previous reference projects.')
pdf.save()

