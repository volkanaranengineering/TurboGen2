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
pdf=Canvas('TurboGen2_Mechanical.pdf',pagesize=(W,H));pdf.setTitle('TurboGen2 | Mechanical preliminary design')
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
    text(38,34,'TURBOGEN2    /    MECHANICAL DESIGN',9,'B',teal)
    text(557,34,tag.upper(),9,'M',gray,'right');line(38,45,557,45)
    text(38,84,title,26,'B');para(109,lead)
    line(38,793,557,793);text(38,811,'T-MATS   /   16 DEC 2026      •      PRELIMINARY     /     MECH 01',8.5,'M',gray)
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

import design as data
from xml.sax.saxutils import escape
def r(k,layout='B',rev='final'):return data.get(k,rev,layout)
def comp(k,layout='B'):return [a for a in data.bom if (a['kW'],a['revision'],a['layout'])==(k,'final',layout)]
def section(k,layout,y):
 z=r(k,layout);s=(k/200)**.5;scale=483/z['length'];mid=y+129
 a=z['PM'];cp=z['cp'];cc=z['cc'];tx=z['tx'];tl=z['tl'];tail=z['tail'];end=z['length']
 dr=z['dr'];cd=z['cd'];dc=z['dc'];eye=z['eye'];dt=z['dt'];od=z['caseOD'];ds=z['ds'];ex=z['exh']
 X=lambda x:49+scale*x
 svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 258" width="1350" height="645"><rect width="540" height="258" fill="white"/>']
 def poly(p,fill,edge=ink,w=.55):
  path=pdf.beginPath()
  for j,(xx,yy) in enumerate(p):(path.moveTo if j==0 else path.lineTo)(xx,H-yy)
  path.close();pdf.setFillColor(HexColor(fill));pdf.setStrokeColor(HexColor(edge));pdf.setLineWidth(w);pdf.drawPath(path,fill=1,stroke=1)
  pts=' '.join(f'{xx-27:.2f},{yy-y:.2f}' for xx,yy in p)
  svg.append(f'<polygon points="{pts}" fill="{fill}" stroke="{edge}" stroke-width="{w}"/>')
 def seg(x1,y1,x2,y2,c=gray,w=.6):
  line(x1,y1,x2,y2,c,w);svg.append(f'<line x1="{x1-27}" y1="{y1-y}" x2="{x2-27}" y2="{y2-y}" stroke="{c}" stroke-width="{w}"/>')
 def label(x,yy,st,c=ink,sz=9):
  text(x,yy,st,sz,'B',c,'center')
  svg.append(f'<text x="{x-27}" y="{yy-y}" text-anchor="middle" font-family="Arial" font-size="{sz*.91}" fill="{c}">{escape(st)}</text>')
 def shape(p,c,stroke=ink):
  for sign in [1,-1]:poly([(X(x),mid+sign*h*scale) for x,h in p],c,stroke)
 def box(x,l,lo,hi,c):shape([(x,lo),(x+l,lo),(x+l,hi),(x,hi)],c)
 cyan='#6FC9CD';silver='#ADBBC7';copper='#EDB45F';hot='#D67853';flow='#DDF3F7';gas='#FCE7D6'
 # Paired meridional outlines. The bore and bearing stations follow the load model.
 box(0,a,0,z['pma_od']/2,'#E8EEF2')
 box(0,a,z['pma_od']/2-6*s,z['pma_od']/2,gray)
 L=z['L'];xo=(a-L)/2
 box(xo,L,dr*.5+s,dr*.93,'#466B80')
 box(xo-15*s,L+30*s,dr*.57,dr*.75,copper)
 for j in range(15):
  box(xo+j*L/15,L/34,dr*.77,dr*.90,silver)
 box(xo,L,0,dr*.50,silver);box(xo,L,dr*.5-9*s,dr*.5-4*s,cyan);box(xo,L,dr*.5-4*s,dr*.5,ink)
 box(0,a+20*s,0,z['ds2']/2,silver)
 for x in [22*s,a-22*s]:
  box(x-8*s,16*s,z['ds2']/2,z['ds2'],copper)
 box(a+4*s,46*s,0,ds*1.1,gray)
 for x in [a+9*s,a+33*s]:box(x,10*s,0,ds*1.04,silver)
 shape([(a+50*s,dc*.70),(a+92*s,dc*.70),(cp-21*s,eye*.5),(cp+22*s,dc*.69),(cc,dc*.79),(cc,ds),(cp-45*s,ds),(a+50*s,ds*1.3)],flow)
 shape([(a+50*s,dc*.7),(a+50*s,ds*1.32),(cp-20*s,ds*.64),(cp-22*s,ds*.84),(a+57*s,ds*1.48),(a+57*s,dc*.7)],silver)
 shape([(cp-35*s,ds*.5),(cp-35*s,eye*.5),(cp-10*s,eye*.49),(cp+16*s,dc*.5),(cp+30*s,dc*.5),(cp+30*s,ds*.5)],cyan)
 for i in [0,1,2]:
  shape([(cp-(34-i*8)*s,ds*.62),(cp+(15+i*5)*s,dc*(.4+.04*i)),(cp+(19+i*5)*s,dc*(.4+.04*i))],teal)
 box(cp+10*s,.14*dc,dc*.50,dc*.80,cyan);box(cp-16*s,cc-cp+16*s,dc*.80,dc*.84,teal)
 shape([(cc-6*s,cd*.49),(cc+18*s,z['ci']*.5),(tx,od*.22),(tx,od*.41),(cc+z['cl'],cd*.5),(cc,cd*.5)],gas)
 box(cc,tx-cc,cd/2+14*s,cd/2+20*s,gray)
 box(cc,z['cl'],cd*.5-4*s,cd*.5,hot);box(cc+15*s,z['cl']-15*s,z['ci']*.5,z['ci']*.5+4*s,hot)
 for i in range(5):box(cc+(5+i*20)*s,6*s,cd*.5-4*s,cd*.5,white)
 box(cc-10*s,28*s,cd*.39,cd*.43,ink)
 shape([(cc+18*s,cd*.41),(cc+50*s,cd*.45),(cc+z['cl']*.94,cd*.40),(cc+60*s,cd*.38),(cc+38*s,cd*.36)],copper,orange)
 shape([(cc+z['cl'],cd*.50),(tx,od*.43),(tx,od*.45),(cc+z['cl'],cd*.52)],silver)
 box(tx,tl,0,od/2,gas);box(tx,tl,od/2-7*s,od/2,gray)
 if layout=='A':
  shape([(tx,ds/2),(tx+12*s,dt*.46),(tx+28*s,dt*.50),(tx+50*s,dt*.5),(tx+tl-20*s,dt*.26),(tx+tl,dt*.21),(tx+tl,ds/2)],hot)
  box(tx+9*s,dt*.115,dt*.50,dt*.61,copper)
  for i in range(3):shape([(tx+(14+12*i)*s,ds*.6),(tx+(24+10*i)*s,dt*.44),(tx+(32+10*i)*s,dt*.44)],orange)
 else:
  for i,(root,tip) in enumerate(data.detail[k,'final','B']):
   xb=tx+i*60*s
   box(xb+31*s,18*s,ds*.5,root*.5,hot)
   shape([(xb+31*s,root*.5),(xb+52*s,root*.5),(xb+44*s,tip*.5),(xb+32*s,tip*.5)],orange)
   shape([(xb+1*s,tip*.5),(xb+17*s,tip*.5),(xb+25*s,root*.5),(xb+10*s,root*.5)],copper)
   box(xb,60*s,tip*.5+2*s,od*.5-7*s,silver)
 shape([(tx+tl,od*.46),(end,ex*.5),(end,55*s),(tail,55*s),(tx+tl,ds)],gas)
 shape([(tx+tl,od*.46),(end,ex*.5),(end,ex*.5+4*s),(tx+tl,od*.46+5*s)],gray)
 box(tail,end-tail,0,55*s,silver)
 box(a+38*s,tail-a-15*s,0,ds/2,silver)
 box(a+38*s,tail-a-15*s,0,z['bore']/2,white)
 if layout=='B':
  for i in range(3):box(tx+(i*60+31)*s,18*s,0,ds*.5,hot)
 for x in [a+75*s,tail]:
  box(x-.47*ds,.94*ds,ds,ds*1.39,gray)
  box(x-.28*ds,.56*ds,ds*.5,ds,copper)
 for x in [a+70*s,end-40*s]:
  for sign in [1,-1]:
   if x<cp:xx=X(x);yy=mid+sign*dc*.54*scale;dx=0;dy=-sign*12
   else:xx=X(x);yy=mid+sign*ex*.34*scale;dx=14;dy=0
   seg(xx,yy,xx+dx,yy+dy,teal if x<cp else orange,1.6)
   for v in (-1,1):seg(xx+dx,yy+dy,xx+dx*.6+v*dy*.25,yy+dy*.6+v*dx*.25,teal if x<cp else orange,1)
 seg(41,mid,539,mid,gray,.4)
 for x,ht,st in [(a*.48,dr*.92,'PMA'),(a+67*s,dc*.70,'Side inlet'),(cp+10*s,.84*dc,'Ti impeller'),(cc+z['cl']*.55,cd*.55,'Combustor'),(tx+tl/2,od*.5,'718 turbine'),(end-70*s,ex*.5,'Exhaust')]:
  xx=X(x);xt=xx-13 if st=='Side inlet' else xx;label(xt,y+17,st);seg(xt,y+21,xx,mid-ht*scale-2)
 for x,st in [(a+20*s,'Coupling'),(tail,'Aft bearing')]:
  xx=X(x);label(xx,y+228,st,gray,8);seg(xx,mid+22,xx,y+218)
 seg(49,y+242,532,y+242)
 for xx in [49,532]:seg(xx,y+229,xx,y+247)
 label(289,y+237,f"TG{k}   /   {layout}      {end:.0f} mm overall",teal,10)
 svg.append('</svg>');Path(f'TG{k}_{layout}.svg').write_text('\n'.join(svg),encoding='utf8')

start('01   /   Decision','TG200 and TG400 mechanical design','The earlier savings of 7.1 and 12.4 kg do not survive a component-level comparison. Retain the existing mass allowances for program planning. The radial Inconel wheel also fails the preliminary stress screen.')
for j,k in enumerate(ks):
 z=r(k);x=38+265*j;rect(x,154,254,87,ink)
 text(x+12,177,f'TG{k}    /    {2*k} V DC   •   500 A',12,'B',white)
 text(x+12,206,f"{z['dry_kg']:.1f} kg",22,'B',white)
 text(x+12,226,'Study B dry build   /   unqualified estimate',10,'R','#B7EDE4')
sub(275,'Two layouts using the same material set')
para(299,'A reproduces the optimized cycle’s radial wheel dimensions and tests a single Inconel 718 wheel. B distributes expansion over three axial stages with Inconel 718 discs, vanes and blades. Both use a Ti-6Al-4V centrifugal compressor and a two-pole permanent-magnet alternator (PMA) on a direct drive.')
table(365,['Optimized machine','200 A','200 B','400 A','400 B'],[[lab,*[f"{r(k,a)[key]:.{digits}f}" for k in ks for a in 'AB']] for lab,key,digits in [('Dry build, kg','dry_kg',1),('Body length, mm','length',0),('Package width, mm','width',0),('Package height, mm','height',0),('Hot-section mass, kg','Hot',1),('Core bearing span, mm','span',0)]],[183,84,84,84,84],22,10.5,[0])
para(547,'Each study inherits the same 200 or 400 kW DC target at sea level through 20,000 ft, ISA ±20°C. Those ratings were simulated with the original aggregate turbine maps. Layout B requires its own stage maps, cooling flows and rotor verification before assigning a rating.')
sub(634,'Disposition')
para(655,'Stop the single radial 718 wheel concept at its current speed. Carry B forward for mean-line design and cooled material testing. Keep both designs on hold for hardware release.')
note(705,'Mass boundary','Dry build includes local accessories and converter. It excludes aircraft ducting, remote radiators, battery, fuel, fluids, fire protection and certified containment. All dimensions are preliminary.')
start('02   /   Paired comparison','What changed in the mass estimate?','Both the original and optimized cycles were rebuilt with identical materials, component rules and installation boundaries. Each comparison changes only the cycle-derived geometry within a given layout.')
table(150,['Machine','Original kg','Optimized kg','Saved kg','Saved %'],[[f"TG{a['kW']}   /   {a['layout']}",*[f"{a[t]:.2f}" for t in ('baseline','selected','delta','pct')]] for a in data.audit],[125,102,106,93,93],24,11,[1,3])
sub(307,'Mass changes by group   /   optimized minus original, kg')
groups=['Cold','Burner','Hot','Drive','Exhaust','PMA','Systems']
table(322,['Group','TG200 A','TG200 B','TG400 A','TG400 B'],[[name,*[f"{r(k,a)[g]-r(k,a,'baseline')[g]:+.3f}" for k in ks for a in 'AB']] for g,name in zip(groups,['Inlet and compressor','Burner','Turbine and case','Drive and supports','Exhaust and shield','PMA','Systems and joints'])],[151,92,92,92,92],20,10,[0,2,4])
para(507,'The smaller impeller and diffuser save mass. The exhaust grows by 23.3% in flow area, and turbine mean diameter increases. Torque demand on the core falls, but the shaft stiffness floor controls the diameter. The generator and converter ratings stay fixed.')
para(574,'The earlier airflow model scales the entire core with design flow. The new estimate sizes each part separately. Compare paired differences only. The gap between the old absolute estimates and these dry builds is a change in method and inventory.')
para(638,'Applying a common ±25% mass factor per line item to each pair gives B savings of 0.24–0.83 kg and 0.72–2.30 kg. This is a sensitivity range, not a confidence interval.',sz=10.8)
note(705,'Validation outcome  /  no weight credit','Adding only 1% unmodeled mass to each optimized B build reverses the saving to a 0.67 or 1.32 kg increase. Require paired CAD volumes, supplier masses and weighed hardware before claiming savings.')
for k in ks:
 start(f'0{page+1}   /   Longitudinal sections',f'TG{k}   |   Cutaway comparison',f"Nominal hot-ceiling speed {r(k)['rpm']:,.0f} rpm. Axial positions and diameters follow the mechanical model. Each view fits the sheet independently. The peripheral converter and plumbing are omitted.")
 text(38,162,'A    Single radial wheel   /   stress screen failed',13,'B',orange)
 section(k,'A',170)
 text(38,467,'B    Three axial stages   /   preferred study',13,'B',teal)
 section(k,'B',475)
 text(38,760,'Teal   Titanium compressor       Amber   Windings, bearings and vanes       Rust   Hot rotors',10,'B',gray)
 text(38,779,'Symbolic blade profiles, joints and clearances. Sections are for packaging review only.',9.5,'R',gray)
start('05   /   Component schedule','Study B parts and dimensions','Listed dimensions are outside diameter × axial length in mm, or width × height × length for accessories. Mass includes all pieces on the line. Use components.csv for bores, stock assumptions and layout A.')
def mm(a):
 key=lambda x:f"{a[x]:.0f}"
 return key('OD_or_width_mm')+(' × '+key('ID_or_height_mm') if a['group']=='Systems' else '')+' × '+key('axial_each_mm')
aa,bb=[comp(k) for k in ks]
sel=[i for i,x in enumerate(aa) if x['group']!='Hot' and x['component']!='Joints and fittings']
rows=[[a['component']+(f" ({a['qty']})" if a['qty']>1 else ''),a['material'],mm(a),f"{a['total_kg']:.2f}",mm(b),f"{b['total_kg']:.2f}"] for i in sel for a,b in [(aa[i],bb[i])]]
rows.extend([[name,'—','—',f"{x:.2f}",'—',f"{y:.2f}"] for name,x,y in [('Turbine pack, p. 6',r(200)['Hot'],r(400)['Hot']),('Joints and fittings',aa[-1]['total_kg'],bb[-1]['total_kg']),('Total dry build',r(200)['dry_kg'],r(400)['dry_kg'])]])
end=table(145,['Item (quantity)','Material','200 mm','kg','400 mm','kg'],rows,[134,74,107,48,107,49],18,9.5,[len(rows)-1])
para(end+20,'The twin liners use two shell diameters. Case sizes are bounding envelopes. Bearing and seal weights use equivalent solid fractions. The 7% fittings allowance covers distributed small hardware.',sz=10)
assert end<742
start('06   /   Inconel study','How staging changes turbine stress','The A wheel needs a radial tip speed near 699 m/s. A uniform solid disc at that radius produces a center stress of 1,656 MPa, even before blade pull or thermal gradients. This rejects the simple 718 sizing assumption.')
sub(160,'B   /   three-stage axial alternative')
para(184,'For equal nominal work, mean diameter is the radial diameter divided by √3. Size the annuli from hot-ceiling gas flow at 205 m/s axial speed, 85% open area, logarithmic pressure spacing and linear temperature spacing. Use 60 or 84.9 mm stage pitch. All rotating and stationary hot rows use 718.')
st=[x for x in data.stage_rows if x['revision']=='final']
table(245,['Unit / stage','Hub Ø','Mean Ø','Tip Ø','Span','Disc kg','Blades kg'],[[f"TG{x['kW']}   /   {x['stage']}",*[f"{x[t]:.1f}" for t in ['hub_mm','mean_mm','tip_mm','height_mm']],f"{x['web_kg']:.2f}",f"{x['blades_kg']:.2f}"] for x in st],[102,67,68,66,64,71,81],20,10,[2,5])
para(407,'Diameters and radial spans in mm. The last-stage tip reaches 548 m/s. Total hot mass also includes the nozzle vanes, shroud and case. Stage geometry assumes aggregate cycle work is preserved.',sz=10)
sub(467,'Peak-speed stress screens for both ratings  /  MPa')
table(484,['Stage','Solid + pull','Through bore','Straight blade','Tapered blade'],[[str(x['stage']),*[f"{x[t]:.0f}" for t in ['center_MPa','bored_MPa','blade_MPa','tapered_MPa']]] for x in st[:3]],[61,106,116,116,120],21,10.5,[2])
para(592,'The reference forged 718 disc has typical 0.2% yield near 955 MPa at 649°C [1]. A through bore near the shaft diameter leaves negligible margin. Use integral webs with stub shafts for the next analysis. The constant-area last blade also lacks margin. A 35% tip-to-root area taper reduces nominal pull stress to 609 MPa.')
note(705,'No material release','The comparison uses a typical forging value, not a blade allowable. Root concentration, thermal stress, creep, defects, vibratory loading, fatigue life, overspeed and joint preload remain unresolved.')


def param(y,lines):
 table(y,['Parameter','TG200','TG400'],[[label,*[format(r(k)[key],fmt) for k in ks]] for label,key,fmt in lines],[271,124,124],20.5,10.7)
start('07   /   Cold section and PMA','Compressor and electrical machine','A side inlet feeds an unshrouded centrifugal impeller behind the generator. Both layouts retain the titanium impeller, diffuser and case. A flexible direct coupling separates the PMA and core bearing pairs.')
param(152,[('Impeller eye OD, mm','eye','.1f'),('Impeller exit OD, mm','dc','.1f'),('Cold disc center stress, MPa','discTi_MPa','.0f'),('Combustor barrel hoop stress, MPa','hooptube_MPa','.1f'),('Liner outer diameter, mm','cd','.1f'),('Active combustion length, mm','cl','.0f')])
para(317,'The inlet eye passes the largest sampled volume flow at 145 m/s with 90% open area and a hub diameter of 1.30 times shaft OD. The Ti disc estimate omits the hub bore, blade pull and temperature gradient. A through bore can nearly double nominal hoop stress. Evaluate an integral hub before selecting the attachment.')
sub(398,'Two-pole PMA with active rectification')
param(412,[('Rotor OD over sleeve, mm','dr','.1f'),('Active stack, mm','L','.0f'),('Electrical frequency at design, Hz','frequency','.1f'),('Peak steady torque, N·m','pm_Nm','.1f'),('Peak model line current, A RMS','pma_A','.1f'),('Sleeve tension estimate, MPa','sleeve_MPa','.0f'),('PMA loss at hot ceiling, kW','pm_loss','.1f'),('Peak total electrical losses, kW','total_electrical_loss','.1f')])
para(617,'Size active length from rated torque at 30 kPa shear stress, using the outer rotor radius. Allow a 1.0 / 1.4 mm radial air gap. The 718 retaining sleeve surrounds segmented NdFeB magnets. Sleeve stress includes magnet inertia. Verify interference, eddy loss, rotor temperature and demagnetization.')
note(705,'Cooling and current','Both converters supply 500 A DC. The AC current reaches 584 A against the model limit of 600 A. The electrical loss budget includes generator, converter and cable. No radiator is sized here.')
start('08   /   Shaft line','Shaft, bearing and lateral modes','The hot turbine drives the compressor before passing net power to the PMA. The core shaft sees gross turbine torque. Using generator torque alone would understate that demand.')
param(154,[('Peak core torque, N·m','turbine_Nm','.1f'),('Core shaft outside diameter, mm','ds','.0f'),('Bore outside integral webs, mm','bore','.1f'),('Nominal torsion shear, MPa','shaft_shear_MPa','.1f'),('PMA shaft outside diameter, mm','ds2','.0f'),('Core bearing bore × rpm, mm·rpm','DN',',.0f')])
para(317,'A 1.5 torque multiplier and a provisional 55 MPa shear screen set a lower bound. The larger 38 / 54 mm shaft allocation controls. Locate one thrust-reacting bearing and one floating support on each shaft. Axial thrust, bearing contact loads, lubricant supply and heat soak remain unknown.')
sub(396,'B   /   equivalent synchronous speeds, rpm')
rows=[]
for x in data.modes:
 if x['layout']=='B' and x['revision']=='final' and x['support_N_m']!=3e8:
  rows.append([str(x['kW'])+'  '+x['shaft'],'Rigid' if x['support_N_m']=='pinned' else '100 MN/m',*[f"{x[t]:,.0f}" for t in ['rpm1','rpm2','rpm3','rated_rpm']]])
table(412,['Rotor','Support','Mode 1','Mode 2','Mode 3','Design'],rows,[88,91,82,85,88,85],19,10,[0,2,4,6])
para(608,'A uniform Euler–Bernoulli shaft model with lumped wheels predicts two core modes and one PMA mode below design speed. Startup crosses these bands. A coupled Campbell diagram with actual shaft steps, coupling stiffness, bearing damping and gyroscopic effects is required.')
note(705,'Bearing selection remains open','Bearing envelopes represent packaging only. The high speed index and possible critical-speed crossings require supplier selection, thermal fits and a damped unbalance-response study.')
start('09   /   Cooling sensitivity','Can 718 stay cool enough?','Turbine gas reaches 1,282 K in the archived load cycle. A 922 K metal screening target requires about 45% cooling effectiveness with 486 K coolant. The target refers to the alloy data point, not a life allowable.')
sub(161,'New steady calculations at 20,000 ft, ISA +20°C')
bleed=read('bleed.csv');assert len(bleed)==40 and all(int(x['matched']) for x in bleed)
rows=[]
for x in bleed:
 if x['kW']!=200 or x['ft']!=20000:continue
 other=next(t for t in bleed if t['kW']==400 and all(x[key]==t[key] for key in ['ft','etaT_drop','bleed']))
 rows.append([f"{85-float(x['etaT_drop'])*100:.0f}%",f"{float(x['bleed'])*100:.0f}%",f"{float(x['T4_K']):.1f}",f"{float(x['fuel_kg_h']):.2f}",f"{float(other['fuel_kg_h']):.2f}",'Over limit' if x['within_T4']==0 else 'Within'])
assert len(rows)==10 and sum(row[-1]=='Over limit' for row in rows)==3
table(176,['Turbine η','Bleed','T4 K','200 kg/h','400 kg/h','1,350 K'],rows,[83,66,81,91,91,107],21,10.5,[2,7])
para(432,'Fuel columns give kilograms per hour for the two ratings. The model removes compressor air without crediting its return to the turbine. The second sweep reduces map efficiency by two points at design. These are sensitivity cases using the optimized cycle, not a validated cooled-stage model.')
sub(517,'What happens to sea-level savings?')
para(541,'At sea-level ISA, only 2% unrecovered air raises TG200 fuel from 106.60 to 108.92 kg/h. This exceeds the original unbled 108.50 kg/h. TG400 changes from 213.21 to 217.84 kg/h. The original hardware may also require cooling, so a fair comparison needs separate matched cooling models.')
para(622,'At the hot ceiling, 4% bleed and 83% design efficiency leave only 14 K of steady gas-temperature headroom. Six percent exceeds the 1,350 K limit. No transient headroom has been established for these cases.')
note(705,'Interpretation','Cooling effectiveness is a temperature ratio. It does not specify how much air the blade requires. Determine heat flux, mixing, internal passage losses and service life before assigning sustained power.')
start('10   /   Inertia sensitivity','What changes in the load transient?','The original simulation assumes shaft inertia independently of the component buildup. Replacing it with geometric estimates changes the time response even when electrical output and cycle maps stay fixed.')
sub(158,'Polar mass moments  /  kg·m²')
rows=[]
for k in ks:
 for layout in 'AB':
  vals=[q for q in data.inertia if q['revision']=='final' and q['layout']==layout and q['kW']==k]
  parts=[q['annulus_kgm2'] for q in vals]
  rows.append([f'TG{k}   /   {layout}',*[f'{x:.4f}' for x in parts+[sum(parts),sum(q['simulated_kgm2'] for q in vals)]]])
table(175,['Build','Core','PMA','Combined','Model input'],rows,[115,94,93,104,113],23,11,[1,3])
para(316,'Each rotor uses J = m (OD² + ID²) / 8 with diameters in metres. The estimate sums wheel or disc, blade, shaft, coupling, PMA sleeve, magnets and yoke contributions. It omits rolling elements and treats all fill as uniformly distributed. The estimated B inertia is 46% and 66% of the original inputs.')
sub(416,'Hot ceiling  /  native T-MATS load-cycle reruns')
ir=read('inertia_run.csv');assert len(ir)==2
rows=[]
for a in ir:
 k=int(a['kW']);base=next(v for v in data.dyn if int(v['unit'])==k and v['revision']=='final' and v['case']=='hot_2.5ms')
 assert abs(a['J_kgm2']-sum(q['annulus_kgm2'] for q in data.inertia if q['kW']==k and q['layout']=='B' and q['revision']=='final'))<1e-7
 rows.append([f'TG{k}',f"{float(base['peak_speed_pct']):.3f}",f"{a['speed_dev_pct']:.3f}",f"{float(base['peak_T4']):.1f}",f"{a['peak_T4_K']:.1f}",'Pass' if a['pass'] else 'Review'])
table(434,['Unit','Old ΔN %','New ΔN %','Old T4 K','New T4 K','Duty'],rows,[90,89,92,84,88,76],23,10.6)
para(533,'The original 2.5 ms integration step and 10 s full–90%–full cycle are retained. ΔN is maximum absolute departure from rated speed. Duty covers flow convergence, map range, temperature, bus voltage, speed, tracking and recovery. The inherited hot inlet offset remains open.')
para(617,'The reruns vary inertia alone. A and B stress estimates use the archived peak speed. Recalculate loads with measured mass properties, stage maps, cooling and a tuned control law, including full load rejection.')
note(705,'Interpretation','The dynamic model treats the rotor as a rigid inertia. The lateral modes on page 8 are separate calculations. Neither test establishes safe passage through critical speeds.')

start('11   /   Basis and traceability','How to reproduce the estimates','Inputs come from the original and optimized TurboGen2 cycle files at commit 57ca08c. Calculations use SI units internally for stresses and flow, with dimensions tabulated in millimetres.')
sub(155,'Geometry, structures and assumptions')
para(179,'Mass equals density times cylindrical, annular or shell volume, with explicit solid fractions for blades, slots, milled housings and supports. Assumed kg/m³ values are 4,470 for Ti-6Al-4V [2], 8,220 for aged 718 [1], 7,850 for steel, 7,650 for laminations, 8,960 for copper, 7,500 for magnets and 2,700 for aluminum.')
para(258,'Use a length factor s = √(kW / 200). The burner estimates volume from 4 ms residence time, average gas temperature, combustor exit pressure and 75% usable annular area. Exit diameter preserves nozzle area around a 110s mm centerbody. Accessory envelopes and minimum walls are assumed.')
para(336,'Rotating solid discs use σ = (3 + ν)ρU² / 8 with ν = 0.30 for 718 and 0.34 for titanium. Blade pull adds mean radial traction over the web edge. Blade stress integrates centrifugal force with uniform or linearly tapered area. Thin-shell pressure stress uses maximum compressor discharge above ambient.')
para(412,'The PMA rotor uses a 5s mm magnet layer and 4s mm sleeve. Thin-ring stress is estimated from sleeve density plus magnet density times the layer thickness ratio, multiplied by outer speed squared. The beam model uses 200 GPa steel, 24 elements plus rotor nodes, and three support conditions.')
sub(505,'Sources and review files')
for yy,title,url in [(531,'[1]  Special Metals  /  INCONEL alloy 718, physical constants and Table 22','https://www.specialmetals.com/documents/technical-bulletins/inconel/inconel-alloy-718.pdf'),(554,'[2]  ATI  /  Ti-6Al-4V Grade 5 technical data sheet, density and properties','https://www.atimaterials.com/Products/Documents/datasheets/titanium/alloyed/ati_6-4_tds_en_v1.pdf'),(577,'[3]  NACA TN 1957  /  rotating-disc equilibrium and thermal stress background','https://ntrs.nasa.gov/api/citations/19930082634/downloads/19930082634.pdf')]:
 text(38,yy,title,10.6,'B',teal);pdf.linkURL(url,(38,H-yy-3,523,H-yy+11),relative=0)
para(609,'The mechanical directory includes design.py, report.py, the MATLAB bleed study, component and stress tables, bearing-mode results, four SVG sections and paired mass checks. Source links above support the material inputs and disc theory. Packaging and mass factors are engineering assumptions.')
note(705,'Required evidence before design release','Close the matched cooled cycle, detailed stress and thermal analysis, rotor dynamics, PMA electromagnetic design, bearing and converter selection, containment and installed mass budget.')
pdf.save()


from pypdf import PdfReader,PdfWriter
from xml.etree import ElementTree
doc=PdfReader('TurboGen2_Mechanical.pdf')
assert len(doc.pages)==11
out=PdfWriter()
for page_no in (2,3):out.add_page(doc.pages[page_no])
with open('Cutaways.pdf','wb') as f:out.write(f)
for k in ks:
 for a in 'AB':ElementTree.parse(f'TG{k}_{a}.svg')
