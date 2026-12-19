"""Build the reviewed manuscript from the pinned project data on Windows."""
from audit import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as C
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from math import sin,cos,pi,atan2
for n,f in zip('SBLGRIM',['calibri','calibrib','calibril','georgia','georgiab','georgiai','consola']):
 fm.registerFont(TTFont(n,'C:/Windows/Fonts/'+f+'.ttf'))
pdf=Canvas('TurboGen2_Thesis.pdf',pagesize=(595,842),invariant=1)
pdf.setTitle('Matching two single-shaft turbogenerators across altitude | TurboGen2')
pdf.setAuthor('TurboGen2 engineering study')
ink='#102C40';deep='#092535';teal='#00746E';mint='#7AE0CA';rust='#BA4A23';gold='#F2A96C';blue='#355E99';gray='#496271';light='#EAF3F2';rule='#C8D9DC';white='#FFFFFF'
page=0
def box(x,y,w,h,col):
 pdf.setFillColor(C(col));pdf.rect(x,842-y-h,w,h,stroke=0,fill=1)
def ln(x,y,X,Y,col=rule,w=.65):
 pdf.setStrokeColor(C(col));pdf.setLineWidth(w);pdf.line(x,842-y,X,842-Y)
def dot(x,y,r,col):
 pdf.setFillColor(C(col));pdf.circle(x,842-y,r,stroke=0,fill=1)
def tx(x,y,t,z=10,f='S',c=ink,a=0):
 t=str(t);x-=a*fm.stringWidth(t,f,z)
 if x<10 or x+fm.stringWidth(t,f,z)>585: print('EDGE',page,t)
 pdf.setFillColor(C(c));pdf.setFont(f,z);pdf.drawString(x,842-y,t)
def para(y,t,x=46,w=503,z=10.9,f='G',c=ink):
 for s in simpleSplit(t,f,z,w):
  tx(x,y,s,z,f,c);y+=z*1.48
 return y
def poly(pts,c):
 p=pdf.beginPath()
 for i,(x,y) in enumerate(pts):(p.lineTo if i else p.moveTo)(x,842-y)
 p.close();pdf.setFillColor(C(c));pdf.drawPath(p,stroke=0,fill=1)
def arrow(x,y,u,v,c=teal,w=1.6):
 t=atan2(v-y,u-x);ln(x,y,u,v,c,w)
 poly([(u,v)]+[(u-7*cos(t+q),v-7*sin(t+q)) for q in [-.46,.46]],c)
def rotor(x,y,r,base,blade,hub):
 dot(x,y,r,base)
 for i in range(30):
  t=2*pi*i/30
  def pt(l,a):return x+r*l*cos(t+a),842-y-r*l*sin(t+a)
  p=pdf.beginPath();p.moveTo(*pt(.49 if i%2 else .235,0))
  p.curveTo(*pt(.64,.035),*pt(.83,.30),*pt(.96,.49))
  p.lineTo(*pt(.953,.512));p.curveTo(*pt(.8,.38),*pt(.62,.14),*pt(.49 if i%2 else .235,.12));p.close()
  pdf.setFillColor(C(blade));pdf.drawPath(p,stroke=0,fill=1)
 for size,col in [(.255,hub),(.222,base),(.115,blade),(.086,base)]:dot(x,y,r*size,col)
def section(x,y,r,names=True):
 # Schematic meridional section with paired blade rows and generator laminations
 def block(a,b,w,h,c):box(x+r*a,y+r*b,w*r,h*r,c)
 def shape(pts,c):poly([(x+r*a,y+r*b) for a,b in pts],c)
 block(0,-4,490,8,gray)
 for i in [-1,1]:
  def pair(a,b,w,h,c):block(a,i*b-(h if i<0 else 0),w,h,c)
  pair(5,9,91,44,ink);pair(10,11,79,11,teal);pair(10,26,79,20,'#C97541')
  for j in range(12):pair(12+j*6.4,27,2,18,gold)
  for a in (98,292,436):pair(a,6,15,12,gray);pair(a+4,7,6,9,rule)
  shape([(x1,i*b) for x1,b in [(121,5),(130,17),(163,27),(191,73),(209,73),(209,5)]],teal)
  shape([(x1,i*b) for x1,b in [(120,37),(140,37),(162,45),(181,79),(190,79),(166,39),(145,31),(120,31)]],blue)
  for j in range(4):ln(x+(148+j*9)*r,y+i*12*r,x+(176+j*8)*r,y+i*(39+j*9)*r,mint,1)
  pair(198,78,98,6,gray);pair(214,33,74,4,gray)
  shape([(xx,i*b) for xx,b in [(223,42),(232,69),(279,68),(306,50),(283,41)]],'#FFD9B4')
  for j in range(4):shape([(xx,i*b) for xx,b in [(231,46+5*j),(278-j*6,53),(232,50+5*j)]],rust)
  for j in range(3):
   a=314+j*39;h=[13,21,33][j]
   pair(a,43-h/2,9,h,rust);pair(a+15,5,13,38-h/2,gray);pair(a+14,43-h/2,16,h,'#D17D45')
  shape([(xx,i*b) for xx,b in [(304,53),(429,65),(489,77),(489,72),(430,60),(304,48)]],ink)
  shape([(xx,i*b) for xx,b in [(420,7),(420,24),(489,9)]],gray)
 if names:
  for a,t in [(48,'PMA'),(158,'Impeller'),(254,'Burner'),(370,'Turbine'),(460,'Exit')]:tx(x+r*a,y+99*r,t,10,'B',gray,.5)
def cap(y,s):return para(y,s,z=9.5,f='S',c=gray)
def head(y,s):tx(46,y,s,14.5,'B',teal)
def table(y,headers,rows,widths,ht=23,marks=()):
 assert sum(widths)==503,sum(widths)
 for i,row in enumerate([headers]+rows):
  mark=i-1 in marks;box(46,y,503,ht,ink if not i else '#D6EEE9' if mark else '#F1F5F6' if i%2 else white)
  x=46
  for j,(val,w) in enumerate(zip(row,widths)):
   f='B' if not i or mark else 'S';sz=min(10.6 if i else 9.7,(w-10)/max(.01,fm.stringWidth(str(val),f,1)))
   if sz<8:print('SMALL',page,val)
   tx(x+w-6 if j else x+6,y+ht*.66,val,sz,f,white if not i else teal if mark else ink,int(j>0));x+=w
  y+=ht
 ln(46,y,549,y);return y
def plot(y,h,series,x0,x1,b,t,xt,yt,lab):
 X=lambda a:84+450*(a-x0)/(x1-x0)
 Y=lambda a:y+h*(t-a)/(t-b)
 for a in yt:ln(84,Y(a),534,Y(a));tx(76,Y(a)+3,f'{a:g}',9,'S',gray,1)
 for a in xt:tx(X(a),y+h+15,f'{a:g}',9,'S',gray,.5)
 tx(309,y+h+33,lab,9.5,'B',gray,.5)
 for pts,col,width in series:
  p=pdf.beginPath()
  for i,(u,v) in enumerate(pts):
   if not b<=v<=t:print('LIMIT',page,v);break
   (p.lineTo if i else p.moveTo)(X(u),842-Y(v))
  pdf.setStrokeColor(C(col));pdf.setLineWidth(width);pdf.drawPath(p)
def legend(y,ls):
 for j,(s,c) in enumerate(ls):
  x=50+500*j/len(ls);ln(x,y,x+16,y,c,2.6);tx(x+22,y+3,s,9.6,'B',c)
chap=[(2,'Abstract and principal findings'),(3,'Contents and notation'),(4,'1   Introduction and research design'),(6,'2   System architecture and matching'),(9,'3   Turbomachinery models'),(13,'4   Design decisions and iterations'),(17,'5   Results and numerical checks'),(23,'6   Engineering interpretation'),(25,'7   Conclusions and recommendations'),(26,'A   Simulated jury review'),(27,'B   Reproduction and data lineage'),(28,'C   References and primary records')]
def start(title,kicker):
 global page
 if page:pdf.showPage()
 page+=1;tag='p'+str(page);pdf.bookmarkPage(tag)
 if page==1:return
 cat=[s for i,s in chap if i<=page][-1]
 if page in dict(chap):pdf.addOutlineEntry(cat,tag)
 else:pdf.addOutlineEntry(title,tag,1)
 tx(46,36,'TURBOGEN2   /   '+cat.upper(),9,'B',teal);tx(549,36,'TG200    +    TG400',9,'M',gray,1);ln(46,48,549,48)
 tx(46,83,kicker.upper(),9.5,'M',rust)
 tx(46,121,title,min(24,501/fm.stringWidth(title,'R',1)),'R')
 ln(46,792,549,792);tx(46,811,'ENGINEERING THESIS      /      REVIEWED EDITION                                          MODEL  6cf37ba',8.4,'M',gray)
 tx(549,812,f'{page:02}',11,'B',ink,1)
def body(y,*items):
 for item in items:
  if item.startswith('#'):head(y+2,item[1:]);y+=24
  elif item.startswith('='):box(46,y-13,503,26,light);tx(55,y+4,item[1:],10.2,'M',teal);y+=35
  else:y=para(y,item)+12
 if y>808:print('LOW',page,y)
 return y
def panel(y,title,st):
 box(46,y,503,74,light);box(46,y,3,74,teal);tx(58,y+18,title,11.4,'B',teal)
 if para(y+35,st,58,478,10.2,'S')>y+81:print('PANEL',page)
def finish():pdf.save()
g=paired[:105];a=data('refined/TG200/assessment.csv');hot=a[-1];sea=a[2]
start('','')
box(0,0,595,842,deep)
for j in range(22):ln(0,317+18*j,595,317+18*j,'#133547',.4)
for j in range(34):ln(18*j,317,18*j,696,'#133547',.4)
rotor(406,504,181,'#0D3B4C','#479E9D',mint)
rotor(156,550,114,'#114556',mint,gold)
ln(46,55,549,55,mint,1)
tx(46,42,'TURBOGEN2    /    ENGINEERING THESIS',10,'B',mint);tx(549,42,'REVIEWED EDITION    01',9,'M',white,1)
tx(44,128,'Matching two single-shaft',34,'R',white)
tx(44,176,'turbogenerators',41,'R',white)
tx(44,225,'across altitude',41,'I',mint)
tx(46,269,'A comparative design study of 200 and 400 kW DC power systems',15,'L',white)
tx(46,292,'with a centrifugal compressor and a cooled three-stage turbine',15,'L',white)
tx(46,737,'TG200   /   400 V DC                             TG400   /   800 V DC',12,'M',mint)
ln(46,759,549,759,'#477079')
tx(46,786,'Meanline aerodynamics   •   T-MATS cycle matching   •   Design uncertainty',11,'S',white)
tx(46,809,'Project research monograph     /     Simulated jury review     /     Evidence revision 6cf37ba',9,'S',gold)
start('Abstract','Research question, method and principal findings')
body(161,'Can a common compressor design reduce fuel use at two power ratings while maintaining an altitude rating? The question arises because an impeller that consumes less shaft power can also deliver less pressure. The turbine then sees a different expansion ratio, and the fuel controller must restore the shaft balance. A component improvement alone cannot answer the system question.',
'This study compares two direct-drive permanent-magnet alternators supplying 200 kW at 400 V and 400 kW at 800 V. It reconstructs five cycle revisions, examines the intervening mechanical trade and audits the last compressor change against a fixed turbine map. A grid of 576 geometries yielded 237 candidates meeting the study filters. The chosen geometry was rematched at 21 altitudes and five temperature offsets. Twelve native Simulink runs assessed a ten-per-cent load reduction and recovery.',
'Both models deliver rated DC power at all sampled points. Relative to the preceding compressor, fuel use falls 1.13% at sea level in the standard atmosphere and 0.91% at 20,000 ft on a day 20 °C above standard. At the latter point the modeled compressor discharge Mach number falls from 1.177 to 1.118. Diffuser static pressure recovery increases from 0.347 to 0.369.',
'Restoring the earlier diffuser loss coefficient while retaining the new geometry reverses the sign of the fuel benefit at 18 of 105 states per size. A steeper assumed low-flow loss reduces the minimum steady combined pressure–flow margin from 23.24% to 7.89%. Neither model identifies physical surge inception.',
'The defensible outcome is a geometry for further testing and a quantitative specification of the measurements most likely to change its ranking. The two ratings share similarity assumptions. Their nearly identical specific performance provides a scaling check, without independent evidence about size effects.')
panel(700,'Scope and status','This project monograph uses archived simulations. A simulated examination and revision record appears in Appendix A. No human examination, degree award, hardware qualification or experimental validation is claimed.')
start('Contents and notation','Reader’s guide   /   select a chapter to navigate')
for j,(i,s) in enumerate(chap[2:]):
 y=161+j*30;tx(46,y,s,12,'B' if j<7 else 'S',ink);tx(545,y,f'{i:02}',11,'M',teal,1);ln(46,y+9,549,y+9)
 pdf.linkRect('',f'p{i}',(46,842-y-7,549,842-y+14),relative=0,thickness=0)
head(481,'Symbols and reporting conventions')
table(496,['Symbol','Meaning','Unit'],[['W, Wc','Physical and corrected mass flow','kg/s'],['N, s','Mechanical speed and normalized corrected speed','rpm, fraction'],['PRc, PRt','Compressor rise and turbine expansion ratios','dimensionless'],['T3, T4, T5','Compressor exit, burner exit and turbine exit total temperature','K'],['Cp, η','Static recovery coefficient and efficiency','fraction'],['U, Cm, Cu','Blade, meridional and circumferential velocity','m/s'],['ISA, ΔT','Standard atmosphere and imposed inlet offset','°C offset'],['SFC','Fuel flow divided by DC power delivered','g/kWh']],[82,322,99],25)
cap(746,'Gas-path station numbers follow the cycle. Where the diffuser uses local subscripts 2 and 3, they refer to the impeller and diffuser exits. Hot ceiling means 20,000 ft at ISA +20 °C. Sea ISA means sea level at zero offset.')
start('Why compressor work matters','1.1   /   Introduction')
body(156,'A 200 kW generator at the hot ceiling asks its turbine for almost 444 kW. More than half goes straight back into the compressor. At sea level, where air is denser, compressor demand rises by a further 122 kW. These two numbers explain why optimizing the generator in isolation misses much of the design problem.',
'The project began with a demanding combination of objectives. Retain the electrical rating as inlet density changes, reduce sea-level fuel consumption and limit rotating mass. An apparently attractive solution can fail any of three tests. It can run out of pressure, require an implausible wheel stress or depend on an uncertain loss estimate.')
head(342,'From the requirement to a testable design')
for j,(t,s) in enumerate([('01   Specify duty','DC output and atmosphere'),('02   Size the cycle','Balance work and flow'),('03   Screen the rotor','Stress, mass and inertia'),('06   Rematch both sizes','Solve 210 rated cases'),('05   Select geometry','Rank feasible variants'),('04   Build stage maps','Bleed, work and losses'),('07   Exercise controls','Ramp load and restore'),('08   Challenge claims','Vary loss and peak curve'),('09   Define tests','Measure or revise')]):
 x=46+176*(j%3);y=363+83*(j//3);box(x,y,151,58,ink if j in (0,8) else light)
 tx(x+9,y+22,t,10.9,'B',white if j in (0,8) else teal);tx(x+9,y+41,s,9.5,'S',mint if j in (0,8) else gray)
for y in [392,558]:
 for x in [197,373]:arrow(x+2,y,x+22,y)
for x in [197,373]:arrow(x+22,475,x+2,475)
arrow(474,422,474,444);arrow(122,505,122,527)
ln(550,558,562,558,rust,1.4);ln(562,558,562,475,rust,1.4);arrow(562,475,550,475,rust)
cap(611,'Figure 1.1   The arrows follow the design sequence. The return path carries measured losses back into the component maps. Chapters 2–3 establish the model, Chapter 4 records the choices and Chapters 5–7 evaluate them.')
body(674,'The central comparison holds the turbine maps and electrical demand fixed. It asks how much fuel the revised cold section saves, where the operating line lies relative to calculated pressure peaks, and which conclusions survive less favorable assumptions.')
start('What a matched cycle can establish','1.2   /   Technical context and research questions')
body(158,'A map-based model connects different descriptions of the same mass flow. The compressor supplies pressure and flow at a shaft speed. The turbine accepts a flow set by its inlet state and expansion ratio. The exhaust must pass the resulting gas. A consistent operating point must satisfy all three descriptions and leave enough shaft power to serve the electrical load.',
'#Where this work fits','The T-MATS user guide [1] describes the component-based thermodynamic modeling environment. The present project adds scaled electrical components, a fuel governor and its own numerical matching routines. The steady tables and native time histories therefore have different evidential roles.',
'The ideal normal-shock relation [2] describes a particular discontinuity in a perfect gas. Applying it to two local Mach numbers helps rank transonic exposure. It cannot resolve a swept passage shock. Experimental work on surge inception [3] uses pressure measurements to investigate the onset mechanism. A static map peak omits those observations and the dynamics of the connected volume.',
'#Questions posed before interpreting results','Q1. Can both shaft systems balance at rated power at every sampled atmospheric state, and what do load steps reveal beyond steady matching?',
'Q2. When the turbine, generator and speed schedule stay fixed, do changes in impeller and diffuser geometry reduce fuel use? How dependent is the answer on the chosen diffuser loss?',
'Q3. Does the apparent distance to a pressure maximum survive changes in the assumed shape of the low-flow branch? What independent evidence would justify an operating limit?')
panel(703,'Method of inquiry','Pair each revision by rating, altitude and temperature. Use identical demand for each comparison. Distinguish numerical verification, parameter sensitivity and experimental validation throughout.')
start('One shaft, two energy paths','2.1   /   System boundary')
body(156,'Air enters a single centrifugal stage. Most flow passes through the burner while a portion bypasses combustion to cool the turbine. Three axial stages drive the impeller and a permanent-magnet alternator on the shared shaft. Power passes through a rectifier and cable to the DC bus.')
section(50,331,1)
cap(457,'Figure 2.1   Conceptual longitudinal section. Copper indicates the alternator windings and hot rows. The central journal transmits torque to the compressor and electrical machine. Axial lengths and supports are schematic.')
table(506,['Interface','TG200','TG400'],[['Rated bus demand','200 kW / 400 V','400 kW / 800 V'],['Nominal DC current','500 A','500 A'],['Hot-ceiling shaft speed','45,000 rpm','31,820 rpm'],['Hot-ceiling inlet mass flow','1.0424 kg/s','2.0847 kg/s'],['Shared rotating inertia','0.0611 kg m²','0.3457 kg m²']],[215,144,144],24)
body(689,'The larger unit doubles flow area by scaling linear dimensions by √2. Dividing speed by √2 preserves tip velocity. This construction explains the identical specific fuel results. It leaves size-dependent clearance, heat transfer and Reynolds effects unresolved.')
start('Closing the gas path','2.2   /   Corrected coordinates and numerical method')
body(156,'Define θ as inlet total temperature divided by 288.15 K and δ as inlet total pressure divided by 101.325 kPa. Reference speed is 46,612 rpm for TG200 and approximately 32,960 rpm for TG400. Normalization lets one nondimensional map serve both scales.',
'=Wc = W √θ / δ             s = N / (Nref √θ)                        (2.1)',
'For each altitude the solver interpolates five atmosphere knots. The added ISA offset changes temperature while static pressure stays fixed. The scheduler multiplies design speed by the greater of 0.90 and the following fraction, with altitude h in feet.',
'=f = (0.90 + 0.10 h/20000) √(Tin / 268.561 K)                     (2.2)',
'#Three coupled residuals','The search variables are compressor Rline, an exhaust pressure parameter and scaled fuel flow. Interpolation returns compressor pressure ratio and efficiency. The burner calculation sets T4, followed by bleed mixing. The trial turbine expansion and downstream duct determine the exhaust pressure available to drive nozzle flow.',
'=r1 = corrected turbine flow − mapped capacity                     (2.3)',
'=r2 = air + fuel − nozzle flow                                    (2.4)',
'=r3 = (Pturb − Pcomp − Pgenerator − Paux) / 200000 W             (2.5)',
'The dense grid uses damped Newton updates and a finite-difference Jacobian. A separate simplex search produces trim files and part-load cases. The residuals use mixed engineering scales. The numerical tolerance alone has no direct physical uncertainty interpretation.')
panel(698,'Acceptance rules  /  refined/TG200/verify_envelope.m','Require residual below 10⁻⁷, electrical state norm below 10⁻⁵, valid map and electrical flags, T4 below 1,350 K, turbine tip speed at most 700 m/s, positive exhaust pressure head and load error below 0.01 W.')
start('Where 444 kW goes','2.3   /   Electrical model and energy accounting')
body(155,'The controller regulates bus voltage by adjusting extraction torque. The generator model interpolates efficiency in shaft speed and torque. The rectifier uses voltage and current. A current-limited constant-power load sits beyond the resistive cable. Voltage feasibility, current saturation and finite torque lag can interrupt the link between command and delivery.')
head(275,'TG200 at the hot ceiling   /   shaft power in kW')
for j,(s,v,c) in enumerate([('Compressor',224.547,teal),('Delivered DC',200,blue),('Electrical losses',17.996,rust),('Auxiliaries',1.333,gray)]):
 x=46+sum([224.547,200,17.996,1.333][:j])*503/443.876
 box(x,298,v*503/443.876,37,c)
 if j<2:tx(x+12,322,f'{s}   {v:.2f}',12,'B',white)
legend(359,[('Shaft to air',teal),('DC output',blue),('Conversion',rust),('Other drag',gray)])
cap(389,'Figure 2.2   The last two segments account for 18.00 kW of electrical conversion and cable losses plus 1.33 kW of modeled shaft drag. Total turbine power is 443.88 kW. Bar lengths are proportional to power.')
body(455,'Torque times angular speed gives 218.00 kW at the alternator. The modeled electrical chain therefore converts about 91.75% of its mechanical input to useful DC power at this point. Fuel-to-bus efficiency is lower, 23.44%, because the gas path consumes fuel to sustain compression and exhaust energy.',
'=J dω/dt = τturb − τcomp − τgenerator − τaux                       (2.6)',
'The shaft equation accounts for stored rotational energy. A speed governor meters fuel and a separate voltage loop commands extraction. An assumed quadratic plus cubic speed law supplies parasitic losses. These terms are estimated, so closing the equation verifies bookkeeping rather than identifying actual windage.')
panel(704,'Independent arithmetic check','Recomputing drag from the original coefficients and subtracting all shaft loads from turbine power gives an absolute residual below 0.00001 W over 38 archived trims. This represents numerical closure only.')
start('Distributing turbine work','3.1   /   Three axial stages')
body(156,'The mechanical study raised concern about the original radial wheel. Its staged alternative retained Inconel 718 and reduced mean blade speed. The inverse calculation chose a 170.94 mm TG200 mean diameter and a 241.75 mm TG400 mean diameter. Both give U = 402.77 m/s and axial velocity 205 m/s.')
turb=data('aero/TG200/rows.csv')
for i,v in enumerate(turb):
 x=68+80*i;h=v['span_mm']*1.12
 poly([(x,333-h),(x+45,333-h-4),(x+52,333+h+4),(x+7,333+h)],teal if i%2 else blue)
 tx(x+26,336,v['row'],10,'B',white,.5)
 if i:
  for sign in [-1,1]:ln(x-30,333+sign*(turb[i-1]['span_mm']*1.12+4),x+3,333+sign*h,ink,1)
cap(423,'Figure 3.1   Reference annulus development. Row heights follow the TG200 exit spans. Axial spacing is schematic. V denotes a stationary vane and R denotes a rotor.')
table(464,['Row','Span mm','Inlet °','Exit °','Mach','Work kW'],[[r['row'],*[f'{r[f]:.2f}' for f in ('span_mm','entry_deg','exit_deg','Mach')],f"{abs(r['power_kW']):.2f}"] for r in turb],[65,95,81,81,81,100],21,(1,3,5))
body(643,'Rotor work per unit mass is U times the decrease in absolute swirl. Loading 0.878 and inlet temperature 1,223.65 K close the inverse target of 447.43 kW at expansion ratio 5.2903. This reference sets geometry. After compressor rematching the hot point moves to 443.88 kW. Angles use the stationary vane or rotating blade frame, measured from axial.')
start('Cooling changes the work balance','3.2   /   Gas temperature and metal temperature')
body(156,'Cooling air has already absorbed compressor work. Diverting it reduces burner airflow, then returns mass at successive turbine rows. In the six-row calculation an injection adds enthalpy with zero incoming swirl. Effective map efficiency divides total row work by the ideal expansion work of the mixed flow.')
for j,(r,q) in enumerate(zip(turb,[1.3,1.5,.8,1,.4,.5])):
 x=74+79*j;ln(53,258,534,258,teal,2);arrow(x,258,x,311,teal,q*2.1)
 tx(x+8,289,f'{q:.1f}%',9,'B',teal);box(x-20,315,48,30,ink);tx(x+4,334,r['row'],10,'B',white,.5)
 if j<5:arrow(x+29,330,x+56,330,rust)
cap(369,'Figure 3.2   Shares of inlet air delivered to each row sum to 5.5%. At the refined hot point this represents 57.3 g/s in TG200 and 114.7 g/s in TG400. Row placement is an engineering assumption.')
body(433,'The aggregate Simulink turbine accepts the entire bleed return at its inlet. Map work represents staged injection. At the refined TG200 hot point the burner outlet is 1,205.24 K and the mixed inlet is 1,169.63 K. Treating both as T4 would create an apparent temperature benefit of 35.62 K without changing the machine.',
'=Tm = (H Taw + C Tcool) / (H + C)                                  (3.1)',
'The earlier thermal replay balances effective gas conductance H and coolant heat-capacity rate C. Film effectiveness sets adiabatic wall temperature Taw. The earlier first vane reached 887 K with nominal assumptions and 990 K with weaker cooling. These are row averages from the aero revision. No new refined metal-temperature result is inferred.')
panel(701,'What the 922 K reference means','The earlier work adopted approximately 1,200 °F as a material comparison point. It supplies no allowable stress, dwell time or creep margin. Local leading-edge cooling and rotating feed pressure still require analysis.')
start('Impeller velocity triangles','3.3   /   Titanium centrifugal stage')
body(154,'The model treats air as an ideal gas with cp = 1,004.5 J/kg K and γ = 1.4 for map generation. Eye flow solves continuity on the subsonic axial branch. The shroud rotates through this axial stream. Its relative tip Mach number can therefore exceed one even when the inlet flow is subsonic.')
for j,(p,title) in enumerate([('old_','Previous impeller'),('','Refined impeller')]):
 x=74+250*j;y=440;u=526.847;cm=hot[p+'Cm2'];ct=hot[p+'Cu2']
 tx(x-12,246,title,12,'B')
 for i,b,c,d,color in [(0,0,0,u,rust),(0,u,cm,ct,blue),(0,0,cm,ct,teal)]:arrow(x+i*.31,y-b*.31,x+c*.31,y-d*.31,color,2)
 for i,(s,val,color) in enumerate([('U',u,rust),('Cu',ct,teal),('Cm',cm,gray),('Wu',ct-u,blue)]):tx(x+77,304+i*27,f'{s:2}   {val:6.1f}',10.5,'M',color)
 ln(x,y,x+58,y,gray)
cap(466,'Figure 3.3   Exit velocity triangles at hot-ceiling corrected coordinates, m/s. Orange shows blade speed, blue the relative velocity and green the absolute velocity. Multiply by √θ for the physical speed at this inlet.')
body(532,'=Cu = σ U − Cm tan β             H = U Cu                           (3.2)',
'The backsweep angle β is measured from radial. Prescribed slip σ = 0.91 reduces tangential velocity. Euler work H follows from zero prewhirl. The calculation iterates Cm against density and open area, with 94% eye and 92% exit area available.',
'Widening the exit reduces the meridional component. Increasing backsweep reduces swirl and work. The absolute discharge angle nevertheless rises because the radial velocity falls faster than the swirl. That distinction matters for separation in the downstream vaneless passage.')
table(692,['Refined, mm','Eye OD','Hub OD','Wheel OD','Exit width','Diffuser OD'],[['TG200','134.00','44.00','215.87','11.00','345.39'],['TG400','189.50','62.23','305.28','15.56','488.45']],[98,75,75,81,83,91],23)
start('A pressure-recovery hypothesis','3.4   /   Diffuser model and shock screening')
body(156,'The vaneless diffuser conserves angular momentum through a prescribed diameter increase. With 96% open exit area, continuity sets radial velocity. The pressure recovery coefficient compares the static pressure rise with the available total-to-static pressure difference.',
'=Cp = (Ps3 − Ps2) / (Pt2 − Ps2)                                   (3.3)',
'The preceding compressor applied a fixed coefficient of 0.214 to discharge kinetic energy. The refined model changes that coefficient with diameter ratio d, width ratio t, TG200-equivalent inlet width b in mm and absolute exit Mach M. The form below is a design hypothesis.',
'=F = [(d − 1)/0.6] (9/b) [2/(1 + t)]                               (3.4)',
'=K = 0.214 + 0.09(F − 1) + 0.20(t − 1)² + 0.16 Z                 (3.5)',
'=Z = max(M − 1, 0)² − 0.177²                                     (3.6)',
'The first adjustment rewards a shorter or wider passage. The second penalizes width change. The last adjusts the assumed transonic loss. Hence the optimization already favors some wider passages. Using the resulting Cp to verify the same assumptions would be circular.',
'#Shock severity versus predicted energy loss','For M above one, the normal-shock equation [2] gives a total-pressure ratio. The search uses 100 times one minus this ratio as a severity indicator. It evaluates the eye in the blade frame and discharge in the stationary frame. Summing these quantities weights the design score. It cannot measure entropy generation through the stage.')
panel(700,'Control experiment','Compute a second full set of pressure and efficiency maps using the selected geometry with K restored to 0.214. Rematch the shaft and exhaust at each state. Chapter 5 compares these results with both previous and refined maps.')
start('A record of the design decisions','4.1   /   Requirements, constraints and alternatives')
body(155,'The design process changed both the hardware concept and the models used to judge it. The following register separates fixed requirements from choices that can be revisited. Each row identifies the evidence that prompted a change or the consequence of retaining an assumption.')
table(245,['Decision','Selected approach','Reason or cost'],[
['Electrical interface','200 / 400 kW at 400 / 800 V','Both buses carry 500 A nominally'],
['Architecture','Direct shaft drive with PMA','Couples electrical torque to gas speed'],
['Sizing condition','20,000 ft at ISA +20 °C','Checks delivery at low inlet density'],
['Scaling','√2 diameters and inverse speed','Preserves U, suppresses scale effects'],
['Cycle objective','50 / 35 / 15 weighting','Prioritizes sea fuel over mass and hot fuel'],
['Exhaust','1.024 pressure ratio at sizing','Larger area required to reduce back pressure'],
['Hot wheel','Three Inconel 718 stages','Radial wheel stress prompted redesign'],
['Cooling','5.5% staged bleed allowance','Metal estimates depend on film coverage'],
['Cold wheel','Ti-6Al-4V, 15 full + 15 splitters','Blade counts remain provisional'],
['Impeller','18° backsweep, 11 mm exit¹','22° missed the pressure target'],
['Diffuser','1.60 diameter, 1.10 width ratios','Recovery depends on assumed losses'],
['Controls','Fixed governor and shaft inertia','Isolates aerodynamic changes'],
['Stability','Compare equal-speed maxima','Requires independent onset data'],
['Mass credit','Defer pending mechanical update','Small changes fall within uncertainty']],[112,169,222],24,(4,6,9,10))
cap(625,'Table 4.1   ¹ TG200 width. The larger machine scales it to 15.56 mm. Earlier pressure and mass screens belong to the revision in which they were used.')
body(670,'The first iteration targeted hot-day fuel consumption. Later decisions placed more weight on sea-level operation and rotor feasibility. The final aerodynamic search held the engine architecture fixed so the comparison could distinguish geometry from changes in turbine assumptions.')
start('From hot-day sizing to a compromise','4.2   /   Cycle search and mechanical consequences')
body(156,'The first search evaluated pressure ratios 4, 5 and 6 with compressor power between 0.85 and 1.35 times net shaft demand. It minimized hot fuel among points below a temperature and wheel-speed ceiling. PR 6 with work split 1.15 gave 82.00 kg/h at the TG200 hot ceiling.',
'The next search normalized three terms to the baseline. Sea fuel was the mean of three equally weighted ISA offsets. The mass estimate scaled core mass with airflow to the power 0.8. The factor 1.15 included an installation allowance.',
'=J = 0.50 Fsea/Fsea0 + 0.35 m/m0 + 0.15 Fhot/Fhot0               (4.1)',
'The fine grid swept PR from 5.55 to 6.20, adjusted work split near a pressure-dependent center and tested four speed schedules and four back pressures. The design screen limited T4 to 1,290 K, radial speed to 697.8 m/s and exhaust-area growth to 25%.')
table(435,['Selected variable','Initial cycle','Revised cycle'],[['Compressor pressure ratio','6.00','5.70'],['Compressor / net power','1.15','1.04'],['TG200 sea mean, kg/h','108.57','106.62'],['TG200 exhaust area, m²','0.04307','0.05310'],['TG200 proxy mass, kg','182.16','175.01']],[229,137,137],24,(2,3))
body(617,'The 23.3% larger exhaust bought a lower assumed back pressure at the expense of packaging volume. The 7.1 kg mass reduction existed in an airflow correlation. A later component build-up reduced the paired difference to about half a kilogram for the staged design. Chapter 6 gives the audit.')
cap(754,'Table 4.2   Source records are design_comparison.csv and the selected trade.csv rows in baseline/ and final/.')
start('The pressure constraint chose 18°','4.3   /   Geometry search')
body(157,'A joint similarity search varied eye diameter, hub diameter, exit width, backsweep, diffuser diameter ratio and width ratio. All 576 combinations were evaluated on the TG200 scale. TG400 inherits the winner. This is a single design search across a scaled family.',
'The score averages 2 Cp + η − Ltip − Lexit over three earlier operating coordinates. The L terms are percentage points while Cp and η are fractions. This deliberate weighting emphasizes high Mach numbers. The score is a ranking preference with no physical units.')
cand=data('refined/candidates.csv')
assert len(cand)==576 and sum(r['feasible'] for r in cand)==237
cut=sorted([v for v in cand if all(v[f]==cand[0][f] for f in ['eye','hub','width','ratio','taper'])],key=lambda x:x['back'])
table(329,['Backsweep','Hot PR','Exit Mach','Cp','Score','Admissible'],[[f"{v['back']:.0f}°",*[f'{v[f]:.4f}' for f in ['PR','M2','Cp','score']],'Yes' if v['feasible'] else 'No'] for v in cut],[94,75,88,73,77,96],25,(2,))
cap(476,'Table 4.3   At matched geometry settings before cycle rematching, 22° ranks highest on the raw score. Its pressure ratio falls below 5.62. This comparison changes only backsweep.')
body(544,'The other filters require at least 4.22 sea pressure ratio, less than 75° discharge angle at the three screening points and less than 1.34 eye relative Mach at the high-speed, high-flow corner. Of 237 survivors, the 18° candidate scored 1.4151. The runner-up scored 1.4136.',
'The winning 134 mm eye and 44 mm hub are the smallest sampled. Its 11 mm width is the largest. A small score difference at several grid limits supports a follow-up search with stress and throat constraints. It provides weak evidence for a unique optimum.')
start('Five versions of the same question','4.4   /   Evolution of the predicted fuel rate')
body(156,'The comparison below holds DC power and ambient condition constant. It distinguishes the first hot-day selection, the sea-weighted cycle, the cooled turbine study and two compressor models. In each revision the engine was matched again.')
labels=['Initial cycle','Sea-weighted cycle','Cooled turbine','First compressor','Refined compressor']
for i,v in enumerate(hist[:5]):
 y=258+38*i;tx(46,y+12,labels[i],10.5,'B');box(171,y,310,15,light);box(171,y,310*v['sea']/112,15,teal if i>=2 else blue);tx(536,y+11,f"{v['sea']:.2f}",10,'M',ink,1)
cap(464,'Figure 4.1   TG200 fuel in kg/h at sea level ISA, zero-based bars. The change of color marks the adoption of the cooled turbine work map. Revisions combine changes to geometry, losses and representation.')
table(512,['Revision','Sea 200','Sea 400','Hot 200','Hot 400'],[[labels[i],*[f"{hist[j][f]:.2f}" for f in ['sea','hot'] for j in (i,i+5)]] for i in range(5)],[155,87,87,87,87],22,(4,))
body(676,'The largest step is 106.60 to 96.19 kg/h. Turbine efficiency and cooling changed together. The first explicit compressor map then raised sea fuel by 0.28 kg/h. Only the final step, from 96.46 to 95.37 kg/h, compares the two centrifugal geometries under the same cooled turbine map.')
start('Where the matched points lie','5.1   /   Component maps')
head(158,'Compressor   /   total pressure ratio')
m=data('refined/TG200/compressor.csv');tm=data('refined/TG200/map.csv')
plot(179,141,[([(v['Wc'],v['PR']) for v in m[i:i+21]],'#91A8AE',1) for i in range(0,252,21)]+[([(v['Wc'],v['PR']) for v in data('refined/TG200/peaks.csv')],rust,1.8),([(v['w'],v['PR']) for v in a[2::5]],teal,3)],1.3,2.7,3,7,[1.4,1.6,1.8,2,2.2,2.4,2.6],[3,4,5,6,7],'TG200 corrected air flow, kg/s')
legend(379,[('12 speed lines',gray),('Extended model peaks',rust),('Rated ISA line',teal)])
head(421,'Turbine   /   effective efficiency, %')
plot(445,133,[([(v['ratio'],100*v['eta']) for v in tm[i:i+24]],c,1.7) for i,c in [(0,gray),(72,blue),(144,teal),(288,rust)]],2.8,5.8,70,95,[3,3.5,4,4.5,5,5.5],[70,75,80,85,90,95],'Turbine total expansion ratio')
legend(635,[('85% speed',gray),('92.5%',blue),('100%',teal),('115%',rust)])
cap(668,'Figure 5.1   Compressor flow doubles for TG400. Each turbine map contains 13 speeds and 24 expansion ratios. Nominal rated turbine ratios span 4.032–5.304. The archived turbine CSVs are identical to the aero revision.')
para(725,'The low-flow peak search continues the equations to the left of the compressor table. It does not supply a measured boundary. Section 5.5 separates the two uses.')
start('Power delivery across the envelope','5.2   /   Rated steady matches')
body(157,'A check of the archived tables found 105 unique altitude and temperature pairs for each rating. Each matched its electrical demand. The largest recorded scaled flow residual was below 0.0000000009. The two units agree in specific fuel use to the precision of the calculation.')
table(243,['ft','ΔT °C','PRc','T4 K','TG200 kg/h','TG400 kg/h','Saving'],[[f"{v['ft']:,.0f}",f"{v['ISA']:+.0f}",f"{v['PR']:.3f}",f"{v['T4']:.1f}",f"{v['refined']:.2f}",f"{paired[i+105]['refined']:.2f}",f"{v['saving']:.2f}%"] for i,v in enumerate(g) if v['ft']%5000==0 and v['ISA']%20==0],[67,56,62,69,88,89,72],21,(1,14))
cap(603,'Table 5.1   Selected grid points. Saving uses the first compressor study at equal DC load. All temperatures are offsets from the local ISA value except burner outlet T4, which is absolute.')
body(665,'Fuel use falls with altitude at fixed electrical output in this particular schedule. The reason is visible in the power balance. From sea ISA to the hot ceiling the modeled compressor demand drops from 346.41 to 224.55 kW for TG200. The result excludes aircraft ram effects, inlet distortion and installation pressure losses.')
start('Part load changes the interpretation','5.3   /   Specific fuel consumption')
head(165,'TG200 rated fuel flow, kg/h')
plot(193,158,[([(v['ft']/1000,v['refined']) for v in g if v['ISA']==dt],c,2) for dt,c in [(-20,blue),(0,teal),(20,rust)]],0,20,65,100,[0,5,10,15,20],[65,70,75,80,85,90,95,100],'Altitude, thousand ft')
legend(406,[('ISA −20 °C',blue),('ISA',teal),('ISA +20 °C',rust)])
cap(435,'Figure 5.2   Fuel is lower at altitude under the prescribed schedule. This chart holds electrical output at 200 kW throughout. It does not predict total mission fuel.')
trim=[v for v in data('refined/TG200/steady.csv') if (v['ft'],v['delta_C']) in [(0,0),(20000,20)]]
table(480,['Point','DC kW','PC kW','Fuel kg/h','SFC g/kWh','Bus η'],[['Sea ISA' if not v['ft'] else 'Hot ceiling',int(v['DC_kW']),f"{v['Pc_kW']:.1f}",f"{v['fuel_kg_h']:.2f}",f"{v['SFC_g_kWh']:.1f}",f"{v['eff_pct']:.2f}%"] for v in trim],[97,65,78,86,96,81],22,(0,3))
body(673,'Halving sea-level demand reduces hourly fuel by only 27.3%. The shaft speed remains scheduled for the ambient state while compressor work rises from 346 to 370 kW. Dividing 69.36 kg/h by only 100 kW raises SFC to 694 g/kWh. A variable part-load schedule merits its own optimization.')
start('Load removal and restoration','5.4   /   Native Simulink time histories')
body(155,'The load falls from rated to 90% between seconds 1 and 2. It returns between seconds 3 and 4. The ten-second records begin at an existing trim. They do not exercise starting or a complete electrical trip.')
head(234,'Cold sea level   /   shaft speed departure, %')
lines=[]
for k,c in zip(K,[blue,rust]):
 tr=data(f'refined/TG{k}/0_-20_2.5ms/trajectory.csv')
 lines.append(([(x['time_s'],100*(x['rpm']/tr[0]['rpm']-1)) for x in tr],c,1.65))
plot(252,115,lines,0,10,-.22,.22,[0,2,4,6,8,10],[-.2,-.1,0,.1,.2],'Time, s')
legend(421,[('TG200',blue),('TG400',rust)])
table(450,['Point','Peak K 200','Peak K 400','ΔN % 200','ΔN % 400'],[[s,f"{v['peak']:.2f}",f"{w['peak']:.2f}",f"{v['rpm_pct']:.3f}",f"{w['rpm_pct']:.3f}"] for v,w,s in zip(runs[:6],runs[6:],['Sea −20','Sea ISA','Sea +20','20k −20','20k +20','Hot half step'])],[125,96,96,93,93],21,(4,5))
cap(619,'Figure 5.3 and Table 5.2   Peak K denotes maximum T4. Halving the 2.5 ms step changes the hottest TG400 result by 0.062 K. Speed excursions stay under 0.20% across the twelve records.')
body(683,'The DC load is a controlled constant-power sink. Exact tracking in the exported records is consistent with that model while limits remain inactive. Bus voltage and shaft speed are more informative about transient response. Maximum bus deviation was below 0.042%.')
start('Which margin is being measured?','5.5   /   Pressure peaks and operability')
body(155,'At equal corrected speed the project locates the maximum of an assumed low-flow pressure curve. A separate 451-point sweep checks the numerical peak search. Both use the same governing equations. The comparison can detect a poor optimizer, but it cannot identify physical instability.',
'=SM = 100 [(PRpeak / PRop) (Wop / Wpeak) − 1]                     (5.1)')
table(290,['Operating point','Previous','Refined','Steeper loss','Pressure only'],[[n,*[f"{x[k]:.2f}%" for k in ['old_margin','margin','stress','pressure_pct']]] for n,x in zip(['Sea −20','Sea ISA','Sea +20','20k −20','20k +20'],[a[i] for i in [0,2,4,100,104]])],[121,88,88,104,102],23,(0,))
cap(447,'Table 5.3   Doubling the low-flow penalty from 0.18 to 0.36 moves the assumed boundary while leaving the operating point fixed. Pressure-only separation omits the flow multiplier in equation 5.1.')
body(507,'The minimum occurs at cold sea level. The pressure factor is 1.01124 and the flow factor is 1.21866. Their product gives 23.24% combined margin. The larger contribution comes from how far the extrapolated peak sits to the left of the operating flow.',
'During restoration of the TG400 load the minimum reaches 22.40% at 4.3125 s. A steeper boundary gives 7.12%. The nominal operating point stays inside the map even though the assumed peak lies outside the low-flow edge.')
panel(700,'An important correction to the stability claim','The auxiliary constant-flow pressure lookup includes a numerical extension. Its SPR output and the Rline edge proxy are excluded. Use measured onset lines, their uncertainties and an agreed acceptance criterion before granting surge credit.')
start('Where the fuel benefit reverses','5.6   /   Paired counterfactual analysis')
body(155,'For each state define saving as 100 × (1 − refined fuel / previous fuel). Repeat with the refined geometry and the original diffuser coefficient K = 0.214. The rematch adjusts pressure, flow and fuel together. The diagrams below use all 105 states per size.')
for j,key in enumerate(['saving','retained']):
 y=267+169*j;head(y-19,['Nominal geometry-dependent loss','Same geometry with K held at 0.214'][j])
 for row,dt in enumerate([20,10,0,-10,-20]):
  tx(82,y+row*19+13,f'{dt:+}°',9,'M',gray,1)
  for i,v in enumerate([r for r in g if r['ISA']==dt]):
   box(90+21.5*i,y+row*19,20.5,18,teal if v[key]>.3 else '#85CBC0' if v[key]>=0 else rust)
   tx(100+21.5*i,y+row*19+12,'+' if v[key]>=0 else '−',9,'B',white if v[key]>.3 or v[key]<0 else ink,.5)
 for i in [0,5,10,15,20]:tx(100+21.5*i,y+109,i,9,'M',gray,.5)
legend(570,[('Above 0.30%',teal),('0 to 0.30%','#85CBC0'),('Fuel increase',rust)])
cap(600,'Figure 5.4   Columns are altitude in thousand ft and rows are ISA offsets in °C. The sign pattern is identical at both scales. A minus sign means the earlier design consumes less fuel.')
body(661,'The nominal range is +0.817% to +1.163%. With the earlier coefficient, it becomes −0.222% to +0.209%. At ISA −20 °C the sign reverses from 13,000 ft upward. There are 18 reversals per machine. This deterministic sensitivity test gives no probability for either outcome.')
start('Mass and stress remain open','6.1   /   Mechanical interpretation')
body(156,'A radial wheel provided a convenient first power balance. Its simplified Inconel disc calculation gave a stress near 1,656 MPa. That screening concern drove the three-stage layout. Spreading the work reduced the mean blade speed, while adding discs, row clearances and cooling feeds.')
table(255,['Dry mass basis','TG200 initial','Selected','TG400 initial','Selected'],[['Flow correlation','182.16','175.01','327.08','314.64'],['Radial build-up A','131.15','130.95','315.13','314.50'],['Staged build-up B','121.06','120.53','284.26','282.75']],[139,96,86,96,86],26,(2,))
cap(384,'Table 6.1   Earlier estimates in kg. Compare the two entries within each size and row. Different methods use different component boundaries. Comparing across rows does not establish a measured saving.')
body(450,'The staged build-up indicates reductions of 0.53 kg and 1.51 kg. Adding just 1% to the selected estimates reverses them to increases of 0.67 and 1.32 kg. Consequently the study carries no verified weight credit for the latest geometry.',
'#The impeller change reopens the hub design','A 44 mm eye hub around the earlier 38 mm shaft envelope leaves 3 mm of radial space. TG400 leaves about 4.1 mm. These geometric differences do not define the actual bore. The attachment, fillet stress and growth of the rotating assembly can disqualify an attractive flow path.')
panel(700,'Before changing the mass budget','Update the component models with the final annulus, hub and cooling passages. Check stress, modes, hot clearances, bearing loads and overspeed capability. Recompute inertia before identifying the governor response.')
start('Which uncertainties matter most?','6.2   /   Scope, sensitivity and engineering interpretation')
body(156,'The previous cooled turbine study varied effective efficiency while holding corrected capacity fixed. The new compressor study varies a different loss model. These experiments have different reference cycles and cannot be added together. They nevertheless show which assumptions can overturn a ranking.')
table(251,['TG200 sea ISA experiment','Fuel kg/h','Reference kg/h','Change kg/h'],[['Aero, turbine −3 points','101.462','96.186','+5.276'],['Aero, turbine −6 points','107.273','96.186','+11.087'],['Refined compressor','95.374','96.464','−1.090'],['Refined with fixed K','96.346','96.464','−0.118']],[190,89,119,105],25,(2,3))
cap(401,'Table 6.2   The first two rows isolate the earlier turbine efficiency perturbations. The last two compare the new compressor against its immediate predecessor. The fuel response includes rematching.')
body(467,'At the sea-level reference, restoring the old diffuser coefficient removes about 89% of the apparent compressor saving. At the hot ceiling the reduction is about 91%. A pressure survey across the diffuser is therefore the most direct check of the compressor decision.',
'For absolute mission fuel, turbine efficiency merits separate attention. A rig map must cover the relevant corrected speeds and cooling conditions. The earlier weak-cooling temperature result also makes sustained operation a thermal question, even where the power residual is small.',
'The model excludes inlet recovery in flight, transient thermal gradients, deterioration, installation losses and production scatter. No probability distribution or confidence interval is supported by these deterministic parameter changes.')
start('Conclusions and next experiments','7.1   /   Answers to the research questions')
body(157,'#Q1   Does the shaft balance close?','Yes, within the modeled domain. All 210 nominal rated cases match. The hot-ceiling TG200 result is 71.77 kg/h at 200 kW and the TG400 result is 143.54 kg/h at 400 kW. The 12 native runs recovered their initial loads. These results concern static inlet conditions and a modest command excursion.',
'#Q2   Does the geometry save fuel?','Under the revised loss assumptions, yes. The 18° candidate lowers the hot discharge Mach indicator and raises calculated recovery. The earlier coefficient nearly removes the gain and reverses the ranking in 18 states per size. Treat the previous fuel budget as the planning reference until a measured recovery curve supports a revision.',
'#Q3   Is the pressure-peak distance robust?','Only its sign survives the specific sensitivity tested. Its magnitude depends strongly on the assumed low-flow branch. At the limiting steady state, pressure alone separates operation and peak by 1.12%. The data support a stability investigation, with no hardware surge clearance.')
head(550,'Proposed evidence sequence')
for j,(s,t) in enumerate([('01','Measure impeller and diffuser pressure recovery at both scales.'),('02','Obtain onset boundaries with inlet condition and uncertainty recorded.'),('03','Measure cooled turbine work and verify local metal temperatures.'),('04','Update mass and inertia, then repeat the matched and transient tests.')]):
 y=579+27*j;tx(47,y,s,10,'M',rust);tx(78,y,t,11.4,'S')
panel(703,'Recommended disposition','Retain the current geometry as a preliminary candidate. Give priority to cold, high-altitude comparison points for loss sensitivity and cold sea level for dynamic stability. Reassess the hub before freezing the impeller.')
start('Simulated jury review','Appendix A   /   Objections and revisions')
body(156,'This examination is an internal critical review of the project record and manuscript. It represents anticipated questions from a thesis committee. The changes below were incorporated into this edition. No external examiner or institution has endorsed the results.')
for j,(title,reply,ref) in enumerate([
 ('Can two sizes count as independent validation?','The largest difference between TG400 fuel and twice TG200 fuel is below 0.000001 kg/h. The text now identifies the shared scaling law and counts 105 unique environments.','2.1 • 5.2'),
 ('Does the proposed correlation reward its own geometry?','The full fixed-loss comparison replaces the two-point argument. Eighteen reversals per rating appear in the new sign chart. The conclusion is conditional on measured recovery.','3.4 • 5.6'),
 ('Is the pressure peak a demonstrated surge line?','The text separates pressure and flow factors, identifies continuation beyond the map and excludes the numerical SPR tail. It reports a 7.12% transient sensitivity minimum.','5.5'),
 ('Why does the cycle appear to lose so much weight?','The paired mass comparison distinguishes the airflow proxy from the component build-up. A 1% allowance reverses both staged savings. No weight credit is taken.','6.1'),
 ('Is a perfect power response evidence of governor quality?','The load law, speed traces, half-step checks and actual voltage excursions now accompany command tracking. Six strict atmosphere exceptions remain visible.','2.3 • 5.4 • B'),
 ('Did the temperature calculation qualify the material?','The 887 K estimate is assigned to the earlier aero study. The revised text distinguishes gas temperature from metal life and requests local thermal evidence.','3.2 • 6.2')]):
 y=245+87*j;ln(46,y,549,y);tx(46,y+19,title,11.7,'B',teal);tx(549,y+19,ref,9,'M',rust,1);para(y+39,reply,46,499,10.1,'G')
start('Reproduction and audit trail','Appendix B   /   Reference revision 6cf37ba')
body(156,'The thesis reanalyzes archived calculations. It does not claim a new T-MATS run. Keep the repository tree intact. Use a separate checkout at the pinned revision for simulation inputs and the thesis folder from this edition for the independent audit.',
'#Run the analytical audit','From thesis/ run python audit.py, then python make.py. The first script reads the archived CSVs and recalculates the four tables below. The second builds the manuscript using ReportLab and Windows fonts. The prose and engineering judgments refer to this revision only.')
table(349,['Output','Rows','Audit question'],[['history.csv','10','Do all revisions use the same load and weather?'],['paired.csv','210','What changes with fixed diffuser loss?'],['balance.csv','38','Does work close after modeled drag?'],['runs.csv','12','Do the time bases and minimum margins agree?']],[122,66,315],24)
body(506,'#Recreate the underlying model results','The archived workflow uses MATLAB R2018b, Simulink and NASA T-MATS 1.3.3. Set TMATS_ROOT to Trunk. Follow refined/TurboGen2_Tutorial.pdf for the original project build. Run matched_batch then fixed_batch from each unit directory in separate sessions. Regenerate the audit and duty tables after both sizes finish.',
'The native inlet differed from the interpolated steady target by up to 0.0082 K and 0.0077 kPa. Six of twelve atmosphere flags failed at cold sea level and the two hot-ceiling steps per machine. Compressor and turbine power caps were infinite. These facts limit interpretation of the run checks.')
cap(755,'The 56,012 time samples include the repeated hot cases at half step. They are correlated samples, not independent experiments.')
start('References and primary records','Appendix C   /   Select a reference to open it')
def ref(y,title,desc,url):
 tx(46,y,title,min(11.9,502/fm.stringWidth(title,'B',1)),'B',teal);para(y+20,desc,46,500,10,'G',ink)
 pdf.linkURL(url,(46,842-y-7,549,842-y+13),thickness=0)
ref(161,'[1]   Chapman, J. W., Lavelle, T. M., May, R. D., Litt, J. S. and Guo, T. (2014).','Toolbox for the Modeling and Analysis of Thermodynamic Systems (T-MATS) User’s Guide. NASA/TM-2014-216638. Framework and component conventions.','https://ntrs.nasa.gov/citations/20140012486')
ref(236,'[2]   NASA Glenn Research Center. Normal Shock Wave Equations.','Perfect-gas pressure relations for the local shock severity metric. The study applies these equations separately to relative eye and absolute discharge Mach numbers.','https://www.grc.nasa.gov/www/BGH/normal.html')
ref(311,'[3]   Tamaki, H. (2009). Experimental Study on Surge Inception in a Centrifugal Compressor.','International Journal of Fluid Machinery and Systems, 2(4). DOI 10.5293/IJFMS.2009.2.4.409. Experimental context for interpreting pressure evidence.','https://doi.org/10.5293/IJFMS.2009.2.4.409')
head(402,'Primary project sources by chapter')
url='https://github.com/volkanaranengineering/TurboGen2/tree/6cf37ba5da073868027730330ca143f7479c5ab5/'
for j,(folder,t) in enumerate([('baseline','Initial cycle grid, power split and reference duty • Chapters 1, 4'),('final','Search, map scaling, electrical model and governor • Chapters 2, 4'),('mechanical','Materials, stress screens, mass audit and inertia • Chapters 4, 6'),('aero','Six-row turbine, staged cooling and loss sensitivities • Chapters 3, 6'),('compressor','First meanline maps and previous rated results • Chapters 3–5'),('refined','Candidate grid, pressure peaks, paired runs and traces • Chapters 4–7')]):
 y=438+j*37;ln(46,y-18,549,y-18);tx(46,y,folder+'/',10,'M',teal);tx(150,y,t,10.5,'S');pdf.linkURL(url+folder,(46,842-y-8,549,842-y+15),thickness=0)
panel(692,'Provenance and rights','Project links point to the source revision and require repository access. The diagrams and charts were drawn for this edition from project geometry and tables. The cited publications do not calibrate the assumed coefficients.')
assert page==28
finish()
