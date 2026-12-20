"""Build the reviewed manuscript from the pinned project data on Windows."""
from dynamics import *
from locale_tr import active,loc,upper,finish_tr
suffix='_TR' if active else ''
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as C
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from math import sin,cos,pi,atan2
for n,f in zip('SBLGRIM',['calibri','calibrib','calibril','georgia','georgiab','georgiai','consola']):
 fm.registerFont(TTFont(n,'C:/Windows/Fonts/'+f+'.ttf'))
pdf=Canvas('TurboGen2_Structural_Thesis'+suffix+'.pdf',pagesize=(595,842),invariant=1)
pdf.setTitle('Cilt II | İki türbogeneratörün yapısal tasarımı | TurboGen2' if active else 'Volume II | Structural concept and sizing | TurboGen2')
pdf.setAuthor('TurboGen2 engineering study')
ink='#102C40';deep='#092535';teal='#00746E';mint='#7AE0CA';rust='#BA4A23';gold='#F2A96C';blue='#355E99';gray='#496271';light='#EAF3F2';rule='#C8D9DC';white='#FFFFFF'
page=0
def box(x,y,w,h,col):
 pdf.setFillColor(C(col));pdf.rect(x,842-y-h,w,h,stroke=0,fill=1)
def ln(x,y,X,Y,col=rule,w=.65):
 pdf.setStrokeColor(C(col));pdf.setLineWidth(w);pdf.line(x,842-y,X,842-Y)
def dot(x,y,r,col):
 pdf.setFillColor(C(col));pdf.circle(x,842-y,r,stroke=0,fill=1)
def rawtx(x,y,t,z=10,f='S',c=ink,a=0):
 t=str(t);x-=a*fm.stringWidth(t,f,z)
 if x<10 or x+fm.stringWidth(t,f,z)>(1191 if page==6 else pdf._pagesize[0])-9: print('EDGE',page,t)
 pdf.setFillColor(C(c));pdf.setFont(f,z);pdf.drawString(x,842-y,t)
def tx(x,y,t,*args):rawtx(x,y,loc(t,page),*args)
def para(y,t,x=46,w=503,z=10.9,f='G',c=ink):
 t=loc(t,page)
 if active:z*=.978
 for s in simpleSplit(t,f,z,w):
  rawtx(x,y,s,z,f,c);y+=z*1.48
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
def cap(y,s):return para(y,s,z=9.5,f='S',c=gray)
def head(y,s):tx(46,y,s,14.5,'B',teal)
def table(y,headers,rows,widths,ht=23,marks=()):
 assert sum(widths)==503,sum(widths)
 for i,row in enumerate([headers]+rows):
  mark=i-1 in marks;box(46,y,503,ht,ink if not i else '#D6EEE9' if mark else '#F1F5F6' if i%2 else white)
  x=46
  for j,(val,w) in enumerate(zip(row,widths)):
   val=loc(val,page)
   f='B' if not i or mark else 'S';sz=min(10.6 if i else 9.7,(w-10)/max(.01,fm.stringWidth(str(val),f,1)))
   if sz<8:print('SMALL',page,val)
   rawtx(x+w-6 if j else x+6,y+ht*.66,val,sz,f,white if not i else teal if mark else ink,int(j>0));x+=w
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
def start(title,kicker):
 global page
 if page:pdf.showPage()
 page+=1;tag='p'+str(page);pdf.bookmarkPage(tag)
 if page==1:return
 cat=loc([s for i,s in chap if i<=page][-1],page)
 title=loc(title,page);kicker=loc(kicker,page)
 if page in dict(chap):pdf.addOutlineEntry(cat,tag)
 else:pdf.addOutlineEntry(title,tag,1)
 rawtx(46,36,'TURBOGEN2   /   '+(upper(cat) if active else cat.upper()),9,'B',teal);tx(549,36,'TG200    +    TG400',9,'M',gray,1);ln(46,48,549,48)
 rawtx(46,83,upper(kicker) if active else kicker.upper(),9.5,'M',rust)
 rawtx(46,121,title,min(24,501/fm.stringWidth(title,'R',1)),'R')
 ln(46,792,549,792);tx(46,811,'ENGINEERING THESIS      /      REVIEWED EDITION                                          VOL II    REV D',8.4,'M',gray)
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
def finish():pdf.save();finish_tr()

book=pdf
pdf=Canvas('TurboGen2_Structural_Drawings'+suffix+'.pdf',pagesize=(1191,842),invariant=1)
pdf.setTitle('TurboGen2 | Genel yerleşim | B' if active else 'TurboGen2 | Structural arrangements | B')
def sheet(k):
 s=sqrt(k/200);scale=4 if k==200 else 6
 q=72/25.4*s/scale;X=lambda x:48+x*q;Y=lambda r:367-r*q
 val=lambda x:f'{x*s:.1f}'
 def block(a,b,r,t,c):box(X(a),Y(t),(b-a)*q,(t-r)*q,c)
 def dim(a,b,y,t):
  for z in (a,b):ln(z,y-8,z,y+8,gray);ln(z-3,y+3,z+3,y-3,ink,1)
  ln(a,y,b,y,ink);tx((a+b)/2,y-5,t,10,'B',ink,.5)
 def vd(x,a,b,t):
  for z in [a,b]:ln(x-7,z,x+7,z,ink)
  ln(x,a,x,b,ink);pdf.saveState();pdf.translate(x,842-(a+b)/2);pdf.rotate(90);
  pdf.setFillColor(C(ink));pdf.setFont('B',10);pdf.drawCentredString(0,5,t.replace('HEIGHT','YÜKSEKLİK').replace('.',',') if active else t);pdf.restoreState()
 box(0,0,1191,52,deep);tx(30,34,f'TG{k}    /    Longitudinal section and installation envelope',19,'R',white)
 tx(1160,33,'STRUCTURES     /     GENERAL ARRANGEMENT     •     B',11,'M',mint,1)
 for a in (0,1095):ln(X(a),74,X(a),Y(0))
 dim(X(0),X(1095),79,'OVERALL   '+val(1095))
 for a,b,r,t,label in [(150,430,222,322,'RECTIFIER'),(657.5,832.5,222,307,'ECU'),(172.5,407.5,-352,-212,'OIL'),(527.5,762.5,-352,-212,'COOLER')]:
  block(a,b,r,t,light);tx(X((a+b)/2),Y((r+t)/2),label,11,'B',teal,.5)
 for i in (-1,1):
  def band(a,b,r,t,c):block(a,b,*sorted((r*i,t*i)),c)
  def shape(pts,c):poly([(X(x),Y(i*r)) for x,r in pts],c)
  band(0,290,7.2,16,gray);band(302,890,10,19,gray);band(271,321,19,42,blue)
  band(2.5,265.5,82,89.76,ink);band(61,207,16,35,blue);band(61,207,35,40,gold);band(61,207,40,44,ink)
  band(61,207,45,82,teal);band(37,231,60,77,'#CC7546')
  for x in range(66,206,8):band(x,x+2,60,77,gold)
  for x,r,t,h in [(32,16,32,8),(236,16,32,8),(351,19,38,11),(862,19,38,11)]:
   band(x-h,x+h,r,t,ink);dot(X(x),Y(i*(r+t)/2),4,mint)
  band(290,372,159.8,162,blue)
  band(372,408,159.8,162,blue)
  band(372,376,159.8,173,teal)
  for a,r in [(32,82),(236,82),(351,160),(862,117)]:band(a-3,a+3,32 if a<300 else 38,r,gray)
  band(263,305,16,20,blue)
  band(468,472,172,187,ink)
  shape([(633,185),(639,187),(650,130),(644,130)],ink)
  band(895,899,142,202,gray);band(372,468,172.7,181.3,teal)
  band(429,461,108,172.7,'#96C9C2')
  shape([(413,0),(413,22),(430,108),(440,108),(457,22),(457,0)],teal)
  shape([(382,22),(413,22),(430,108),(419,108),(400,49)],'#46ABA1')
  band(470,635,185.4,187,ink);band(470,900,201,202,gray)
  band(492,608,98,166,'#FCEAD6');band(492,608,98,100,rust);band(492,608,164,166,rust)
  shape([(608,98),(608,166),(653,94),(653,77)],'#FCEAD6')
  for j,r in enumerate(select(blade,k)):
   x=691+56*j;h=r['root_mm']/2/s;u=r['tip_mm']/2/s
   band(x-38,x-18,h,u,gold);band(x-11,x+11,h,u,rust)
   shape([(x-12,0),(x-7.5,h),(x+7.5,h),(x+12,0)],ink)
  band(639,829,127.5,131,ink)
  shape([(829,113),(890,141),(1095,141),(1095,142.5),(890,143),(829,116)],ink)
  band(890,1095,53.75,55,gray)
 for a in (260,850):
  block(a-20,a+20,-219,-179,blue);ln(X(a),Y(-219),X(a),689,gray)
 for x in (260,850):block(x-4,x+4,-179,-89 if x==260 else -122,blue)
 ln(34,367,X(1095)+8,367,gray,.5)
 for a,n in [(130,'PMA'),(435,'C'),(550,'ANNULAR'),(691,'R1'),(747,'R2'),(803,'R3'),(985,'EXIT')]:
  tx(X(a),Y(-204 if a==435 else -172 if a!=550 else -145),n,10,'B',ink,.5)
 for x in (32,236,351,862):ln(X(x),Y(-38),X(x),647,gray,.45)
 for a,b,t in [(32,236,'PMA'),(351,862,'CORE')]:dim(X(a),X(b),645,t+'   '+val(b-a))
 dim(X(260),X(850),683,'MOUNT PITCH   '+val(590))
 F=1002
 for r,col in [(202,gray),(198,white),(187,ink),(180,white),(162,teal),(155,light),(90,ink),(82,teal),(44,gold),(16,gray)]:dot(F,367,r*q,col)
 box(F-160*q,Y(322),320*q,100*q,light);box(F-103*q,Y(-212),206*q,140*q,light)
 for z in (-1,1):
  box(F+z*190*q-47*q,Y(-179),94*q,40*q,blue);dot(F+z*190*q,Y(-199),5*q,white)
 ln(F,Y(332),F,Y(-362),gray)
 dim(F-237*q,F+237*q,79,'WIDTH   '+val(474))
 dim(F-190*q,F+190*q,645,'PIN CENTRES   '+val(380))
 vd(1180,Y(332),Y(-362),'HEIGHT   '+val(694))
 tx(F,367-110*q,'SHIELD   Ø'+val(404),10,'B',ink,.5)
 tx(F,367-260*q,'FRONT PROJECTION',10,'B',teal,.5)
 tx(F,683,'4 × Ø'+val(10)+'    /    LUG t '+val(6),11,'B',blue,.5)
 ln(28,710,1162,710,ink)
 for j,(n,t) in enumerate([('ROTOR CENTRES   /   x FROM FRONT','C   '+val(435)+'       R1   '+val(691)+'       R2   '+val(747)+'       R3   '+val(803)),('BEARING CENTRES   /   x FROM FRONT','PMA   '+val(32)+'  /  '+val(236)+'       CORE   '+val(351)+'  /  '+val(862)),('DIAMETERS   /   OD × ID','CORE   '+val(38)+' × '+val(20)+'       SHELL   '+val(374)+' × '+val(370.8))]):
  tx(30+302*j,732,n,10,'B',teal);tx(30+302*j,753,t,11,'B')
 tx(30,785,'Interfaces in mm. The outer limits include service space. Supports, vanes and wheel contours are schematic. Dimensions govern over scale.',11,'S',gray)
 tx(30,807,'PRELIMINARY ONLY     /     Fits, joints, containment, piping and mount brackets remain open. No manufacturing authority.',11,'B',rust)
 box(929,720,233,99,deep);tx(945,748,f'TG{k}–GA–02     /     B',16,'B',white);tx(945,776,f'A3     •     1:{scale} nominal     •     mm',12,'B',mint);tx(945,800,'TURBOGEN2      /      VOLUME II',10,'M',white)
for k in (200,400):sheet(k);pdf.showPage()
pdf.save();pdf=book
chap=[(2,'Abstract and guide'),(3,'1   Research question'),(4,'2   Benchmark evidence'),(6,'3   Concept and interfaces'),(8,'4   Mass properties'),(11,'5   Rotating structures'),(15,'6   Shaft and bearings'),(17,'7   Stationary structures'),(19,'8   Integration and decisions'),(21,'A   Simulated jury review'),(22,'B   Verification'),(23,'C   Sources and reproduction'),(24,'D   Material inventory'),(25,'E   Structural and rotor review'),(31,'F   Transient rotor dynamics')]
def pair(y,rows,src=out):
 return table(y,['Quantity','TG200','TG400'],[[t]+[format(r[key],fmt) for r in src] for t,key,fmt in rows],[249,127,127])
start('','')
box(0,0,595,842,deep)
for j in range(22):ln(0,304+18*j,595,304+18*j,'#133547',.4)
for j in range(34):ln(18*j,304,18*j,682,'#133547',.4)
tx(46,66,'TURBOGEN2     /     ENGINEERING THESIS                                     VOLUME   II',10,'M',mint)
tx(46,144,'Structural design of',37,'R',white);tx(46,192,'two turbogenerators',37,'R',white)
tx(46,244,'Preliminary sizing, mass properties and rotor mechanics',16,'S',mint)
rotor(384,496,171,'#0D3B4C','#479E9D',mint)
for j in range(31):
 t=j*2*pi/31
 poly([(164+r*cos(t+a),520+r*sin(t+a)) for r,a in [(60,0),(114,.12),(115,.18),(60,.14)]],gold)
dot(164,520,63,rust);dot(164,520,51,deep);dot(164,520,32,rust)
tx(46,745,'200 kW   /   400 V                       400 kW   /   800 V',17,'B',white)
tx(46,787,'CONCEPT STUDY    •    REVISION D    /    INTERNAL TECHNICAL REVIEW',10,'M',mint)
start('Abstract','Study outcome   /   conceptual design')
y=body(159,'A single-shaft turbogenerator must carry the torque that drives its compressor as well as the torque sold as electrical power. This study converts the operating points of Volume I into loads, then asks which structural choices survive a first check of mass, stress and running clearance.',
'The proposed assembly joins solid-centre titanium and nickel-alloy wheels to hollow shaft segments. A flexible link drives a separately supported permanent-magnet alternator (PMA). The larger assembly doubles electrical power but multiplies estimated dry mass by 2.44. Its hot section and alternator grow almost in proportion to volume.')
y=pair(y+2,[('Dry package / kg','dry_kg','.1f'),('Arithmetic sensitivity / ± kg','band_kg','.1f'),('Axial centre from front / mm','cg_mm','.0f'),('Design torque / N m','design_torque','.1f')])
body(y+30,'#Reading guide','01   Question and scope  ·  3          02   Engine and alloy evidence  ·  4–5\n'.strip(),'03   Installation and interfaces  ·  6–7          04   Mass estimate  ·  8–10','05   Wheels and clearances  ·  11–14          06   Shaft dynamics  ·  15–16','07   Cases and supports  ·  17–18          08   Decisions and next tests  ·  19–20','A   Review  ·  21          B   Numerical checks  ·  22          C   Sources  ·  23     D   Materials  ·  24','E   Revision C  ·  25–30     Bore stress, whirl, unbalance and torsion','F   Revision D  ·  31–36     Bearing selection and transient tip clearances')
panel(699,'Design status','The drawings support packaging studies. Blade fatigue, joint preload, rotor response, containment and actual metal temperatures remain unresolved. The selected supports retain positive calculated gaps during the assumed ramps. Thermal lag can sharply reduce them (p. 35).')
start('From cycle output to structural loads','01   /   Introduction')
body(158,'At altitude the machine must keep producing rated DC power as air density falls. At sea level a high compressor flow can make the turbine transmit more torque despite lower shaft speed. A design based only on the electrical nameplate can miss this condition.')
for j,(title,note) in enumerate([('Recover the operating envelope','Read 105 steady points and six trajectories per rating.'),('Choose the load path','Locate bearings, define the shaft joints and reserve service space.'),('Build up mass and inertia','Check the engine boundary against two shaft engines and an APU.'),('Test alternatives','Vary bore, taper, support stiffness and thermal expansion.'),('Revise the concept','Return the selected geometry to the drawings and list open tests.')]):
 y=235+j*59;box(46,y,503,48,light);tx(59,y+30,'0'+str(j+1),16,'M',teal);tx(102,y+18,title,12,'B');tx(102,y+35,note,10,'S',gray)
 if j<4:arrow(70,y+48,70,y+59)
body(558,'#Scope of the evidence','Both machines use the refined 0–20,000 ft, ISA −20 to +20 °C data. The steady grid has 21 altitudes and five temperature offsets. Transient traces include a repeated hot case at a finer step. These are archived simulations. No new cycle runs or physical tests are claimed.')
panel(699,'Working hypothesis','Geometric scaling preserves tip speed and nominal centrifugal stress. A separate mass check tests whether the same resizing rule produces competitive hardware.')


start('What does a comparable engine weigh?','02.1   /   Normalising the comparison')
y=table(154,['Manufacturer record','Published output','Mass','Envelope, mm'],[
['PBS TS100 [1]','180 kW shaft','56.7 / 61.3 kg','829 / 881 × 330 × 398'],
['M250-C47B [2]','650 shp','274 lb','—'],
['SAFIR 5K/G MIS [3]','6 kW + bleed','57 kg','819 × 524 × 468']],[144,108,95,156],29)
y=body(y+27,'The TS100 dimensions exclude exhaust. The SAFIR figure includes its starter-generator and the envelope includes the bleed connection. Its bleed capacity reaches 28.3 kg/min. Dividing its entire mass by 6 kW would charge the air supply to the generator. It therefore informs the installation review only.',
'#A transparent two-point comparison','Use the lighter PBS variant and the 124.28 kg, 484.7 kW Rolls-Royce endpoint. Interpolate on logarithmic axes at the generator input power in final/design.json for each rating. The resulting exponent measures the difference between two products. It carries no population statistics.',
'=m(P) = 56.7 (P / 180)^b      b = ln(124.28/56.7) / ln(484.7/180)')
y=pair(y,[('Reference shaft power / kW','shaft_kW','.1f'),('Engine analogue, this design / kg','analog','.1f'),('Interpolated reference / kg','ref','.1f'),('Using heavier PBS variant / kg','alt','.1f'),('Package if reference substituted / kg','swap','.1f')],audit)
cap(y+18,'Engine analogue = 1.07 × (core + oil system + controls). The replacement keeps all other installed mass unchanged. The small engine alternative changes by 4.3 kg with the PBS variant.')
panel(698,'Why retain 293.5 kg?','TG400 exceeds its lighter reference by 52.1 kg. The comparison mixes different ratings, gearboxes, equipment and altitude duties. It sets a redesign question. It cannot justify removing mass from a physical inventory.')
start('Material selection by load path','02.2   /   Precedent and assumed properties')
y=body(157,'AlliedSignal’s impeller study [4] documents titanium and nickel-alloy practice in small turbine engines. ATI [5] lists compressor applications for Ti-6Al-4V. These sources support the material families. The actual alloys in the benchmark products are undisclosed here.')
y=table(y,['Proposed location','Candidate','Density kg/m³','Sizing assumption'],[
['Impeller and diffuser','Ti-6Al-4V','4,430','E 105 GPa, ν 0.34'],
['Three wheels and blades','INCONEL 718','8,220','E 170 GPa, ν 0.30'],
['Case, liners, tail pipes','718 equivalent','8,220','Hot sheet allowance'],
['Core and PMA shafts','4340 steel','7,850','E 200 GPa'],
['Inlet and PMA jacket','Al alloy','2,700','Cooled housing'],
['PMA sleeve / magnets','718 / NdFeB','8,220 / 7,500','Ring equilibrium']],[154,114,100,135],27)
y=body(y+29,'#What limits the hot section?','The 718 bulletin [7] reports typical 0.2% proof strength of 138.5 ksi, about 955 MPa, for a particular aged forging at 1,200 °F (649 °C). Dividing by 1.25 gives a comparison line of 764 MPa. The assumed 170 GPa modulus is slightly above the roughly 163 GPa tabulated at that temperature. Hot displacement could therefore be larger.',
'The study retains nickel alloy for turbine blades, discs and stationary hot parts. Assigning these parts one density simplifies the budget. Sheet oxidation, blade creep and forging fatigue require different datasets. A 600 MPa titanium comparison line is a project assumption.')
panel(698,'Evidence boundary','TIMET [6] supplies the titanium density. Remaining elastic constants, densities and expansion coefficients are representative inputs. Neither comparison line is an approved allowable or a life prediction.')
start('A serviceable single-speed train','03.1   /   Installation concept')
pdf.saveState();pdf.translate(24,842-148-.46*842);pdf.scale(.46,.46);sheet(200);pdf.restoreState()
body(559,'A front alternator module withdraws axially after uncoupling. Air enters behind the PMA and turns into the impeller. The diffuser feeds an annular burner around the shaft tunnel. Three axial stages return power to the compressor and the PMA. The aft support sits upstream of the exhaust annulus.',
'The coupled rotors share a mean speed. Two bearing pairs let the hot assembly expand independently of the electric module. The flexible element must accommodate offset and axial growth while keeping the torque path continuous.')
cap(749,'Figure 3.1   Reduced TG200 arrangement. The separate A3 drawing set gives both machines at larger scale.')
start('Station schedule and radial stack','03.2   /   Interface control')
y=table(151,['Dimension / mm','TG200','TG400','Function'],[[n,f'{v:.1f}',f'{v*sqrt(2):.1f}',t] for n,v,t in [
('Length',1095,'Front face to discharge'),('Width',474,'Mounting space'),('Height',694,'332 up and 362 down × s'),('PMA span',204,'x = 32 to 236 × s'),('Core span',511,'x = 351 to 862 × s'),('Impeller OD',215.8666,'134 eye, 44 hub × s'),('Diffuser OD',345.38654,'1.60 impeller diameters'),('Barrel length',165,'x = 470 to 635 × s'),('Rotor spacing',56,'28 × s vane offset'),('Exhaust flow OD',282.32973,'110 × s centre body'),('Heat shield OD',404,'430 × s long')]], [160,75,75,193],23)
body(y+30,'#Dimensions follow two rules','For rating P in kW, s = √(P/200). Multiply the TG200 length by s and divide its rotational speed by s. The exhaust outside flow diameter comes independently from the cycle area and the centre body. The larger alternator keeps its existing 45 mm bore and 207 mm stack.',
'The upper deck reserves space for the rectifier and controller. Pumps and a local cooler sit below. The oil and cooling boxes each use 140s mm of height. The front and rear lug groups straddle the axial centre of gravity. Connector bends, heat isolation and actual service access need a three-dimensional check.')
panel(698,'Datum convention','x increases aft from the PMA front face. Radial dimensions reference the shaft axis. Station positions define component centres unless explicitly identified as faces. The drawing gives mount centres and bounding dimensions.')
start('Where the kilograms accumulate','04.1   /   Dry mass budget')
cols=[teal,blue,rust,gray,'#9BBAC3','#E7974C',ink]
for j,r in enumerate(audit):
 x=111;y=160+j*40;tx(46,y+17,'TG'+str(r['kW']),11,'B')
 for g,c in zip(groups,cols):
  w=r[g]*1.42;box(x,y,w,24,c);x+=w
for j,(g,c) in enumerate(zip(groups,cols)):
 x=46+j*72;box(x,240,7,7,c);tx(x+10,247,g,9,'B')
y=table(268,['Assembly / kg','TG200','TG400','Growth factor'],[[g,*[f"{a[g]:.2f}" for a in audit],f"{audit[1][g]/audit[0][g]:.2f}"] for g in groups]+[['Dry total','120.39','293.48','2.44'],['Prior layout B','120.53','282.75','2.35'],['Electrical kW/kg','1.66','1.36','—']],[165,104,104,130],22,[7])
body(y+28,'Scaling a wall and both in-plane dimensions by √2 multiplies its mass by 2.83. Systems grow more slowly because the earlier equipment estimates use individual power laws. The larger machine loses power density even with the same wheel stress.',
'Relative to the earlier mechanical study, TG200 falls by 0.14 kg and TG400 rises by 10.73 kg. Both differences lie inside the estimate sensitivity. The change to three axial wheels does not establish a weight saving.')
panel(698,'Dry boundary','Includes the rectifier, mounts, controls, local cooling and fittings. Excludes fluids, fuel tank, external radiator, remote cables, aircraft structure and a qualified burst enclosure. The Systems line includes 7% of the pre-fittings subtotal.')
start('Component sizing ledger','04.2   /   Selected mass drivers')
names=['Wheel C','Diffuser','Splitter case','Pressure shell','Outer liner','Inner liner','Shroud and casing','Wheel R1','Wheel R2','Wheel R3','Outer exhaust','Heat shield','Flex coupling','Core bearings pair','Rotor yoke','Magnet segments','Retaining sleeve','Stator steel','Cu winding','Jacket and covers','Active rectifier','Lube and pumps','Local cooling','Mounts and ties']
def dimstr(r):return ' × '.join(f"{r[t]:.1f}" for t in ['outer_mm','inner_mm','length_mm'])
rows=[]
for n in names:
 a,b=[one(bom,k,part=n) for k in [200,400]]
 rows.append([n,dimstr(a),dimstr(b),f"{a['kg']:.2f}",f"{b['kg']:.2f}"])
y=table(148,['Part','TG200 / mm','TG400 / mm','kg 200','kg 400'],rows,[126,138,138,50,51],21,[0,7,16,20])
cap(y+19,'Entries use outside diameter × bore × length, or width × height × length for equipment. Wheels show centre thickness. Bearing mass covers two pieces with dimensions per bearing. The full ledger in mass.csv includes all remaining parts, axial centres and calculation bases.')
cap(y+68,'Shell example   π/4 × (374² − 370.8²) × 165 × 8,220 × 10⁻⁹ × 1.45 = 3.68 kg. The final multiplier allows for end features. Equivalent fill above unity also represents multiple pieces.')
start('Inertia, balance and uncertainty','04.3   /   Consequences for the cycle model')
y=pair(155,[('Core rotor inertia / kg m²','Jcore','.5f'),('Front mount reaction at 6 g / N','mount_fore_N',',.0f'),('Aft mount reaction at 6 g / N','mount_aft_N',',.0f')])
y=pair(y+12,[('PMA rotor inertia / kg m²','PMA_J','.5f'),('Combined nominal energy / kJ','kJ',',.0f')],audit)
body(y+29,'#Mass moments','Compute xCG = Σ(mx)/Σm. The 7% distributed allowance acts at the subtotal centroid. For an annulus J = m(D² + d²)/8 in SI units. Integrating r² dm over each web and blade row replaces the annulus expression for the wheels. The energy estimate uses ½Jω² and omits the flexible link and rotating bearing parts.',
'The original final design files assign 0.0988 and 0.3951 kg m² to the core rotors. The new values are smaller. Under the same instantaneous torque imbalance, the acceleration changes inversely with inertia. Controller tuning and overspeed predictions require a fresh coupled simulation.',
'#A deliberately correlated perturbation','Vary all non-system masses by ±15% and all system items before fittings by ±25%, in the same direction. Recompute fittings. This produces 98.4–142.4 kg and 242.7–344.3 kg. These ranges quantify the chosen perturbation only.')
panel(698,'A useful disagreement','The TG400 benchmark substitution gives 241.3 kg, just below the perturbation range. Investigate casing gauge and alternator stack sizing independently. Adding a containment system could move the result in the opposite direction.')
start('A radial finite-element model','05.1   /   Method and boundary conditions')
y=body(155,'A rotating disc resists centrifugal body force through radial and hoop stress. At a free bore the radial traction vanishes, leaving hoop stress to carry the load. Four separate axisymmetric models compare a solid web with a free central hole of diameter 38s mm.',
'=h(r) = h₀ + (h₁ − h₀)(r/R)²       ΔT(r) = ΔTedge (r/R)²'.replace('₀','0').replace('₁','1'))
for j,(a,b,col,label) in enumerate([(44,10,teal,'Impeller   /   44 → 10 mm'),(24,15,rust,'Turbine web   /   24 → 15 mm')]):
 x=55+259*j
 poly([(x+218*t,333+i*1.1*(a+(b-a)*t*t)) for i in [-1,1] for t in (np.linspace(0,1,81) if i<0 else np.linspace(1,0,81))],col)
 ln(x-4,333,x+222,333,white);tx(x+109,404,label,10,'B',ink,.5)
body(439,'Two-node elements interpolate radial displacement u. Strains are du/dr and u/r. Plane stress uses the elastic matrix below. The model subtracts free thermal strain αΔT in each direction and integrates stiffness and applied force with two Gauss points per element.',
'=D = E / (1 − ν²) [1, ν ; ν, 1]      dV = 2π r h dr',
'At the centre u = 0. The bored variant leaves its inner edge free. A distributed 13% impeller mass increment adds centrifugal force without stiffness. Each turbine receives total scalar rim pull mblades rCG ω². The imposed edge gradients are 80 K for titanium and 140 K for 718.')
panel(698,'Limits of plane stress','Centre thickness / radius is 0.41 for C and 0.32–0.41 for R1–R3. These thick hubs warrant a 2D axisymmetric solid model. Plane stress omits axial constraint, slots and contact. Scale the illustrated thicknesses by s.')
start('The bore determines the peak stress','05.2   /   Alternative wheel architecture')
series=[]
for label,c in [('spin',blue),('warm',teal),('bored',rust)]:
 series.append(([(r['r_R'],r['vm_MPa']) for r in select(profiles,200,row='R1',case=label)],c,2))
legend(158,[('R1 spin only',blue),('R1 warm solid',teal),('R1 warm bored',rust)])
plot(179,172,series,0,1,0,1000,[0,.2,.4,.6,.8,1],range(0,1001,200),'Radius / web radius      •      vertical axis in MPa, von Mises')
y=table(404,['Wheel','Spin','Warm','Warm 110%','Warm bored','Rim mm¹'],[[n,*[f"{one(checks,200,row=n,case=t)['peak_MPa']:.1f}" for t in ['spin','warm','speed110','bored']],f"{one(checks,200,row=n,case='warm')['rim_mm']:.3f}"] for n in ['C','R1','R2','R3']],[77,72,78,92,98,86],23,[1])
cap(y+17,'¹ TG200 displacement at nominal speed including the radial gradient. Multiply by √2 for TG400. Stress in MPa is common to both because ωR, shape ratios and gradients are invariant.')
body(585,'R1 reaches 990 MPa at the free bore, against 471 MPa near the solid centre. Even the bored compressor exceeds its 600 MPa comparison line. Retaining a solid centre removes that boundary condition and transfers the design challenge to the end faces.')
panel(698,'Architecture decision','Adopt solid wheel centres and short piloted torque joints. A face connection must next demonstrate preload retention, fretting resistance and manageable local stresses. The smooth solid web is an optimistic representation of that interface.')
start('Redistributing the last blade row','05.3   /   A constant-mass iteration')
y=body(158,'Keep 31 rotating blades per stage, 22s mm axial chord and 11.5% of swept annular volume as metal. The stationary row uses 34 vanes, 20s mm chord and 14% fill. A linear area law gives each blade root area A and tip area λA for span L. Integrate in 500 strips.',
'=A = 2mrow / [31ρL(1 + λ)]       σroot = mrow rCG ω² / (31A)')
y=table(y,['Row','Span mm','Root mm²','Row kg','Tip m/s','MPa','110% MPa'],[[str(r['kW'])+' / '+r['row'],*[f'{r[t]:.2f}' for t in ['span_mm','Aroot_mm2','kg','tip_speed','root_MPa','overspeed_MPa']]] for r in blade],[76,69,76,66,69,63,84],24,[2,5])
for j,(v,c,n) in enumerate([(534.86,rust,'Original   λ = 0.35'),(465.76,teal,'Revised   λ = 0.20')]):
 y=484+31*j;tx(46,y,n,11,'B',c);box(175,y-13,v*.59,16,c);tx(180+v*.59,y,f'{v:.0f} MPa',10,'B')
body(555,'R3 has the longest span. Moving area towards its root raises the TG200 root section from 64.93 to 73.05 mm² and lowers nominal stress by 12.9%. At 110% speed a hypothetical local factor of 1.35 raises 563.6 MPa to 761 MPa. A factor of 1.40 gives 789 MPa, above the 764 MPa comparison line.')
panel(698,'Conditional choice','Carry the taper into blade design only if the 14.61 mm² TG200 tip can house cooling and meet vibration constraints. A change in metal distribution may alter aerodynamic losses. No new blade profile or cooled life has been validated.')
start('Budgeting the cold tip gaps','05.4   /   Differential growth')
y=body(155,'The wheel calculation already includes the radial temperature gradient. Add uniform hub growth, then blade expansion and elastic stretch. Subtract the expansion of the stationary insert. Positive closure consumes clearance.',
'=closure = uFE + α(R ΔThub + L ΔTblade − Rtip ΔTcase) + σroot L/E')
y=table(y,['Stage','Closure','Cold gap','Warm gap','Adverse','Insert ID'],[[str(r['kW'])+' / '+r['row'],*[f'{r[t]:.3f}' for t in ['closure','cold','run','adverse','insert_ID']]] for r in gaps],[85,80,80,80,80,98],23,[0,3,4,7])
cap(y+17,'All entries in mm. Insert ID is the cold diameter at the rotor tip. These are analytical targets. These static values exclude rotor orbit and thermal lag. See page 28.')
body(y+72,'Use matched materials with α = 9 or 14 µm/(m K) for Ti or 718. Compressor hub and case rises are 80 and 100 K. Turbine hub and case each rise 300 K, with 500 K mean blade rise. Applying root stress over the full span overestimates elastic stretch for a blade whose stress falls outward.',
'Target 0.30s mm compressor and 0.35s mm turbine running gaps. The adverse case uses 110% speed, a 50 K cooler housing and 0.08s mm accumulated eccentricity. The smallest remaining TG200 gap is 0.139 mm.')
panel(698,'Integration change','Recess the diffuser entry to clear the cold impeller. Machine segmented shroud inserts inside the 255s mm carrier bore. Confirm thermal lag, whirl amplitude, casing ovality and tip sweep before fixing clearance or map efficiency.')
start('Torque transfer and support loads','06.1   /   Preliminary shaft sizing')
y=body(155,'Recover turbine torque point by point from gross power divided by angular speed. At sea level and ISA −20 °C the TG200 turbine produces 555.4 kW at 40,500 rpm. Its compressor absorbs 333.2 kW. The alternator sees about 52 N m while the turbine transmits about 131 N m.')
y=pair(y,[('Peak sampled speed / rpm','peak_rpm',',.0f'),('Largest sampled gross torque / N m','torque','.2f'),('Sizing torque, 1.50 × peak / N m','design_torque','.2f'),('Minimum OD at 55 MPa shear / mm','min_shaft','.2f'),('Selected section shear / MPa','tau','.2f'),('6 g wheel bending / MPa','bending','.2f'),('Combined equivalent stress / MPa','eq','.2f'),('Front radial reaction / N','radial_fore','.0f'),('Rear radial reaction / N','radial_aft','.0f')])
body(y+30,'=τ = 16T / [πD³(1 − (d/D)⁴)]       σeq = √(σbend² + 3τ²)',
'Use 38/20 and 53.74/28.28 mm OD/ID tubes, leaving room for bearing seats. Apply transverse 6 g loads at the four wheel centres on simple supports. Peak bending uses the largest section moment and the hollow section modulus. This excludes unbalance, self-weight of tubes, gyro loads and joint notches.')
panel(698,'Face connection proposal','Eight face dogs on a 27s mm radius inside a 64s mm pilot flange. With only four carrying load and 6s × 6s mm effective faces, average contact pressure is about 51 MPa. Reserve peripheral clamping hardware within fittings. Preload and pull-off remain open.')
start('Stationary frequencies as a baseline','06.2   /   Linear rotor sensitivity')
y=body(156,'Each rotor uses a one-plane Euler–Bernoulli beam with consistent mass and two equal support springs. Core wheel masses replace the shaft mass inside their webs. The PMA rotating stack acts at midspan. Solve Kφ = ω²Mφ and convert frequency from Hz to cycles per minute.')
y=table(y,['Unit / shaft','k MN/m','Mode 1','Mode 2','Mode 3'],[[f"{r['kW']}   {r['system']}",f"{r['stiffness']/1e6:.0f}",*[f"{r['rpm'+str(i)]:,.0f}" for i in range(1,4)]] for r in modes if r['mesh']==48 and (r['kW']==200 or r['system']=='Straight')],[142,77,92,94,98],20,[3,4,5,9,10,11])
body(y+28,'These are zero-spin frequency estimates. They omit disc tilt inertia, shaft overhangs and gyroscopic moments. The earlier comparison of 30,894 and 36,155 cycles/min with 40,500 rpm therefore describes a stationary frequency ratio. It cannot establish a critical-speed margin.',
'Appendix E replaces that inference with forward whirl crossings. The closest lower crossings for the straight and stepped cores across the three support rates are 30,754 and 35,127 rpm. The straight tube remains the lighter candidate and saves 1.38 kg before fittings.')
panel(698,'Scope of the update','Use pages 26–29 for speed-dependent results. Both shafts cross resonances on the way to the operating range. The forced-response calculation makes the potential consequence of sustained excitation explicit.')
start('Pressure shell and thrust balance','07.1   /   Static pressure loads')
y=body(155,'Estimate the burner differential at each steady point as ambient pressure times compressor pressure ratio minus ambient pressure. Interpolate ambient pressure at 5,000 ft intervals. The maximum differential is 0.336 MPa. A chosen factor of 1.5 sets a 0.504 MPa screening pressure.',
'=σhoop = p Dmean / (2t)        Fend = p π ID² / 4')
y=table(y,['Pressure hardware','TG200','TG400'],[
['Shell diameter × gauge / mm','374 × 1.60','528.9 × 2.26'],['Membrane hoop / axial MPa','58.6 / 29.3','58.6 / 29.3'],['End separation / kN','54.4','108.8'],['Proposed fastener group','16 × M8','16 × M12'],['Effective area per bolt / mm²','36.6','84.3'],['Factored direct tension / MPa','139.4','121.0'],['Impeller force proxy / kN','17.67','35.34'],['Balance land OD / mm','198.5','280.7']],[231,136,136],24)
body(y+28,'Apply another 1.5 multiplier to the separating force for uneven bolt sharing. Bolt stresses exclude preload, joint stiffness, loss of clamp and flange bending. Keep the annular liner free to slide at its aft end. The liner needs separate checks for collapse under reverse differential and thermal buckling.',
'The axial proxy applies the full screening pressure across the impeller annulus outside the eye hub. An opposing backface cavity with inner diameter 38s and 85% of that effective area would leave 2.65 and 5.30 kN if pressures were equal.')
panel(698,'Thrust is an open load case','Turbine reaction, leakage and the actual backface pressure distribution can change even the direction of thrust. Retain bidirectional axial location at the forward core bearing. Obtain a cavity model before assigning a bearing life.')
start('Mounts, bearings and service loads','07.2   /   Installation free body')
ln(76,221,524,221,ink,5)
for x,t in [(122,'Front pair'),(457,'Rear pair')]:
 arrow(x,273,x,225,teal,2);tx(x,291,t,10,'B',teal,.5)
arrow(235,157,235,216,rust,2);tx(249,172,'6 mg at estimated CG',11,'B',rust)
tx(235,246,'x = 459 mm',10,'B',gray,.5)
cap(319,'Figure 7.1   TG200 side view. Pair reactions follow the axial lever arms. Torque acts about the page’s horizontal axis.')
y=pair(342,[('Worst single lug / N','lug_N',',.0f'),('Pin, single shear / MPa','bolt_shear_MPa','.1f'),('Lug bearing / MPa','lug_bearing_MPa','.1f'),('Core bearing DN / mm rpm','DN',',.0f')])
body(y+28,'Use two lugs per station at x = 260s and 850s mm. Divide the larger vertical reaction equally and add the entire design torque reaction across a 380s mm lateral couple. Use 10s mm pins, 6s mm plates and reserve two pin diameters from hole centre to the loaded edge. Check net section and bracket bending once the support frame is defined.',
'Locate each shaft at the front and float it aft. Start with hybrid rolling elements, metered oil jets, scavenge drains and a heat shield ahead of the rear sump. DN is journal diameter times peak speed. It flags a supplier selection problem without predicting life.')
panel(698,'Load assumptions','The 6 g transverse case and gross torque reaction are design probes. The vehicle load spectrum, torque cancellation through the stator, gyroscopic manoeuvres, transport shocks and emergency stops still need agreed combinations.')
start('The electrical rotor also sets a limit','08.1   /   Retention and heat management')
for r,c in [(91,ink),(83,teal),(73,white),(70,gray),(64,gold),(56,blue),(26,white)]:dot(153,257,r,c)
for j,(label,n,c) in enumerate([('Sleeve','Ø88 / 80',gray),('Magnet','Ø80 / 70',gold),('Yoke','Ø70 / 32',blue),('Journal','Ø32',ink)]):
 y=200+36*j;box(287,y-10,10,10,c);tx(306,y,label,11,'B');tx(518,y,n,11,'M',ink,1)
cap(370,'Figure 8.1   TG200 rotor rings in mm. Magnet segmentation and the keyed or bonded interfaces are omitted.')
body(402,'Use a 4s mm nickel sleeve around 5s mm magnet segments. A thin-ring estimate adds the sleeve’s own hoop load to the centrifugal load from an equivalent full magnet ring. Use radii 42s and 37.5s mm for the two mean speeds.',
'=σ = ρs (ω rs)² + ρm (ω rm)² tm / ts',
'The result is 615 MPa at nominal speed and 744 MPa at 110% for either scale. Even a 10% addition to the latter reaches 818 MPa. The hot forging comparison line cannot rate a cold interference-fitted sleeve. Fit stress, magnet contact, thermal expansion and sleeve material condition need their own analysis.',
'At the original TG200 electrical design point the generator and rectifier lose about 8.94 and 8.22 kW. A hypothetical fluid with heat capacity 3.6 kJ/(kg K) and 15 K rise requires 0.32 kg/s for those two losses, or roughly 0.64 kg/s at double loss.')
panel(698,'Packaging consequence','Keep the liquid jacket and local cooler allowance. Check winding, magnet and coolant temperatures during hot restart. Heat rejection to the vehicle and actual pumping power are outside the dry-package estimate.')
start('Which decisions survive review?','08.2   /   Synthesis and next experiments')
y=table(154,['Choice','Evidence driving revision','Remaining decision'],[
['Solid web','R1 bore peak 990 → 471 MPa','Face joint and preload'],
['R3 taper 0.20','Nominal root stress falls 13%','Cooling and vibration'],
['Straight shaft','Second mode farther from band','Run-up response'],
['Separate PMA bearings','204s mm support span','Alignment and oil feed'],
['Balance cavity','High impeller force proxy','Net thrust map'],
['Keep TG400 mass','52 kg reference discrepancy','Resize large housings']],[140,191,172],30)
body(y+31,'#Priority 1   Establish a rotating assembly','Model the wheel faces, clamping features, blade roots and sleeve interference together with measured material curves. Apply hot starts, shutdowns and loss of load. Resolve bolt access, stress at discontinuities and minimum residual contact. Reject geometries that open, slip or accumulate unacceptable strain.',
'#Priority 2   Close the dynamic loop','Return the new inertias and clearances to the cycle and controller studies. Compare transient speeds with a damped rotor model. A rig programme should measure shaft orbits, running gaps and bearing temperatures against predeclared limits.',
'#Priority 3   Challenge the large package','For TG400, reducing the PMA by 10% saves 7.1 kg before fittings. Cutting the exhaust group by 20% saves 3.9 kg. Even together these changes would recover only a fraction of the reference discrepancy.')
panel(698,'Conclusion','The concept supports layout, supplier discussions and further analysis. Appendix F revises the support targets after simulated run-up and coastdown. No absolute safe speed, certified mass, fatigue life or fragment containment capacity follows from this work.')
start('Objections and corrections','Appendix A   /   Internal examination')
body(156,'This is a simulated thesis examination performed during preparation. The questions below test the first calculation pass and record the changes made in Revision B. Appendix E records the Revision C reassessment. No independent jury or approval body participated.')
for j,(t,st) in enumerate([
('01   Is the APU a valid power reference?','Removed bleed-producing equipment from the interpolation. Added the shaft-power boundary, the alternative TS100 mass and the full TG400 discrepancy on page 4.'),
('02   Can a shaft pass through a solid stress model?','Compared a free bore explicitly. Replaced the through shaft by short segments and allocated pilot faces. The flanges remain a source of unmodelled local stress.'),
('03   Does changing the blade remove mass?','Held integrated blade volume constant. Recomputed centroid, pull and inertia. Added local factors of 1.35 and 1.40 to expose the narrow R3 sensitivity on page 13.'),
('04   Is a larger shaft always preferable?','Retained the stepped alternative in modes.csv. Compared three spring rates and two meshes, selected the straight tube and disclosed the low-mode crossings.'),
('05   Did the original dimensional rules fit both PMAs?','Reconciled the larger journal with the inherited 45 mm bearing bore. The ideal similarity diameter of 45.25 mm would conflict with this interface. Recomputed shaft mass and modes.'),
('06   Do positive calculated gaps establish safe running?','Separated uniform growth from the gradient solution. Combined speed, casing temperature and eccentricity in a second calculation. The result excludes forced motion and thermal lag.')]):
 panel(235+j*88,t,st)
start('Checking the numerical implementation','Appendix B   /   Verification against a closed form')
y=body(156,'For a solid disc of constant thickness with no blade mass, temperature gradient or edge traction, the elastic centre stress is (3 + ν)ρω²R²/8. The titanium test uses the actual impeller radius and removes its added mass. The last column returns the real taper, blade allowance and temperature gradient.')
y=table(y,['Elements','Exact MPa','Numeric MPa','Error %','Warm C MPa'],[[r['elements'],f"{r['exact_MPa']:.4f}",f"{r['numeric_MPa']:.4f}",f"{r['relative_pct']:.5f}",'—' if r['elements']==40 else f"{one(checks,200,row='C',case={80:'coarse',160:'warm',320:'fine'}[r['elements']])['peak_MPa']:.4f}"] for r in select(meshes,200,row='C')],[91,100,106,88,118],26,[2])
err=max(abs(one(checks,k,row=n,case='warm')['peak_MPa']-one(checks,k,row=n,case='fine')['peak_MPa']) for k in [200,400] for n in ['C','R1','R2','R3'])
body(y+29,'#Discretisation checks',f'The largest change in warm peak stress between 160 and 320 elements across all eight wheels is {err:.4f} MPa. Each 160-element uniform-disc case must agree with the closed form within 0.01%. The check tests body force, elastic stiffness and radial integration.',
'The beam check compares the first three frequencies for 24 and 48 nominal subdivisions with additional nodes at wheel centres and tube changes. The script stops if any difference exceeds 0.2%. Neither refinement tests missing boundary physics.',
'#Independent accounting','Re-sum every category against the dry mass, assert six transient files and 105 steady states per machine, and require a positive adverse gap in the selected example. The archived tables retain the bored and stepped alternatives for direct inspection.')
panel(698,'Where verification stops','A close numerical match supports the implementation of the idealised equations. The imposed thermal profiles, effective bearing stiffness and local stress factors still require experimental evidence.')
start('Primary records and reproduction','Appendix C   /   Clickable sources')
links=[
('PBS Aerospace   /   Turbine Engines, TS100 table, p. 13','https://www.pbsaerospace.com/api/documents/file/PBS_US_Brochure_Turbine_Engines.pdf?_rsc=1s8aj#page=13'),
('Rolls-Royce   /   M250 and RR300 FIRST Network Directory, 2024, p. 86','https://www.rolls-royce.com/~/media/Files/R/Rolls-Royce/documents/civil-aerospace-downloads/helicopters/2024-m250-rr300-first-network-directory.pdf#page=86'),
('PBS   /   SAFIR 5K/G MIS APU, data sheet, p. 2','https://www.pbs.cz/getmedia/39b2d4e1-4f84-4f47-be94-dac24a01ba14/PBS-Data-Sheet-APU-Safir-5KG-MIS.pdf.aspx?ext=.pdf#page=2'),
('AlliedSignal   /   NASA CR-1998-207928, impeller material precedent','https://ntrs.nasa.gov/api/citations/19980223374/downloads/19980223374.pdf?attachment=true#page=6'),
('ATI   /   Ti-6Al-4V, applications and forms','https://www.atimaterials.com/Products/Documents/datasheets/titanium/alloyed/ati_6-4_tds_en_v1.pdf'),
('TIMET   /   TIMETAL 6-4, physical properties','https://www.timet.com/assets/local/documents/technicalmanuals/TIMETAL_6-4_Properties.pdf#page=6'),
('Special Metals   /   INCONEL alloy 718, Tables 4 and 22','https://www.specialmetals.com/documents/technical-bulletins/inconel/inconel-alloy-718.pdf#page=11'),
('TurboGen2   /   Repository state before Volume II, 5b96126','https://github.com/volkanaranengineering/TurboGen2/tree/5b96126177b4b9cfc6c18bf1d6b04e7a3852e2da')]
for j,(t,url) in enumerate(links):
 y=162+j*30;tx(46,y,f'[{j+1}]',10,'M',gray);tx(78,y,t,11,'B',teal);ln(78,y+7,549,y+7);pdf.linkURL(url,(46,842-y-5,549,842-y+13))
body(427,'#Build the records','From structural/ run python dynamics.py for the calculations and follow the structural README for the transient study and PDF build. The build uses NumPy, ReportLab, and the Windows fonts Calibri, Georgia and Consolas.',
'Inputs under final/TG*/design.json provide the original speed, electrical reference and exit area. mechanical/components.csv supplies purchased equipment from final layout B. Under refined/TG*, compressor.csv and rows.csv define wheel interfaces. envelope.csv and the six time histories provide loads.',
'The CSV outputs retain full numerical precision. Geometry is in millimetres, pressures and stresses in MPa unless stated, masses in kilograms and inertias in kg m². Rounded narrative comparisons apply to this revision.')
panel(698,'Companion drawing set','TurboGen2_Structural_Drawings.pdf contains two A3 sheets. Use stations.csv for axial positions and mass.csv for part envelopes. Clearance targets are listed separately in clearance.csv.')
assert page==23

start('Material inventory by machine','Appendix D   /   Finished mass equivalents')
y=body(156,'The inventory groups the component ledger by its assigned material. It measures finished mass. Forging stock, machining losses, coatings, braze, weld filler and manufacturing scrap require separate procurement estimates.')
rows=[]
for key,label in [('718','INCONEL 718 equivalent'),('Ti64','Ti-6Al-4V'),('4340','4340 shaft steel'),('Steel','Other steel'),('Fe-Si','Electrical steel'),('Copper','Copper'),('Al','Aluminium alloy'),('NdFeB','Magnet segments'),('Hybrid','Hybrid bearing assemblies'),('Mixed','Mixed equipment and fittings')]:
 rows.append([label]+[f"{one(materials,k,material=key)[t]:.2f}" for k in (200,400) for t in ('kg','percent')])
y=table(y,['Material','TG200 kg¹','200 share %','TG400 kg¹','400 share %'],rows,[187,72,86,72,86],25,[0,1,9])
cap(y+19,'¹ Mass columns refer to TG200 and TG400 in kilograms. Shares use each complete dry package as the denominator. Rounding can cause small differences in totals.')
body(y+73,'#What to weigh first','The nickel-alloy allocation increases from 26.4 to 74.8 kg. The shroud and casing alone account for 6.88 and 19.46 kg. A detailed shell model should separate the structural barrel, rails, insert segments and local reinforcement before reducing gauge.',
'The mixed category includes electronics and cooling equipment. Supplier drawings and weighing a representative assembly will provide a stronger check on this category than changing alloy density.')
panel(698,'Accounting rule','Bearing mass represents an assembly. Purchased mixed items remain unallocated by alloy. The ledger preserves that uncertainty instead of treating every kilogram as structural metal.')
assert page==24

start('Recovering the free-bore stress','E.1   /   Structural mechanics correction')
y=body(155,'The former peak was the stress at the first element midpoint. The free surface lies closer to the axis, where hoop stress rises rapidly. At bore radius a the radial traction vanishes. Plane stress then gives the boundary hoop stress directly from the nodal displacement.',
'=σθ(a) = E [u(a)/a − α ΔT(a)]       σr(a) = 0',
'For a uniform spinning annulus with two free edges, radial equilibrium and strain compatibility give σθ(a) = ρω²[(3 + ν)R² + (1 − ν)a²]/4. Applying this independent check at the same radius isolates the sampling error.')
y=table(y,['Uniform test','Elements','Exact MPa','Midpoint','Edge MPa','Edge error %'],[[r['row'],r['n'],*[f"{r[q]:.4f}" for q in ['bore_exact','first_hoop','edge_MPa','edge_error_pct']]] for r in select(verification,200)],[98,65,83,82,81,94],23,[1,4])
body(y+30,'#Consequences for the tapered wheels','At 160 elements the uniform titanium midpoint is low by 1.44%. Boundary recovery reduces that error to 0.0065%. For the actual warm profiles the correction raises C from 770 to 787 MPa and R1 from 977 to 990 MPa. The graph on page 12 samples the interior. Its table now includes the edge.',
'For a stationary uniform solid disc with a quadratic 100 K rise, the exact hoop field is Eα(100 K)[1 − 3(r/R)²]/4. Both 160-element tests agree within 0.009 MPa. This verifies the gradient implementation under prescribed temperatures.')
panel(698,'One limit remains decisive','The free hole is an alternative geometry. A clamped bore, joint face or blade slot imposes different tractions. Resolve the local 3D stress history and the through-thickness field before comparing service life.')
start('Rebuilding the lateral model','E.2   /   Formulation and independent checks')
body(154,'Use two identical bending planes with isotropic supports and a positive forward spin Ω. A circular coordinate combines the planes. The forward harmonic convention is exp(iωt). The real gyroscopic coefficient G contains polar inertias on rotation coordinates. Its real two-plane counterpart is skew-symmetric.',
'=[K − ω²M + ΩωG + iωC] q = f       f = U Ω² e  at  ω = Ω',
'K includes the two support springs. M includes translations and diametral inertia. C uses equal direct dashpots. For undamped synchronous motion solve Kq = Ω²(M − G)q by factoring K and retaining positive inverse squared speeds. Negative whirl roots give the backward branches in magnitude.',
'#Geometry and mass accounting','Each shaft extends beyond both supports. The core runs from x = 302s to 890s mm and the PMA from 0 to 290s. Split coupling mass equally between adjacent ends. The offset of each half from the model node is neglected. Bearing centres remain at the drawn stations.',
'The elements use shear-flexible stiffness with shear factor 0.8, E = 200 GPa and ν = 0.30. Translation and rotation use linear consistent inertia. Replace the shaft mass inside each wheel with its web and blades. Approximate transverse inertia as Jp/2 + mL²/12 using centre thickness or stack length.',
'#Numerical checks','Refining 24 to 48 nominal divisions changes the first two forward crossings by less than 0.062%. Sixteen stationary modes reproduce those full-system crossings within 0.001%. The solver also checks zero-spin degeneracy and the analytical roots of an isolated gyroscopic tilt oscillator.')
panel(698,'Model boundary','The core and PMA share speed but remain laterally independent. A common housing, flexible face joints, fluid-film cross terms and distributed PMA stack stiffness may change the result. Isotropic damping cannot demonstrate stability of the actual machine.')
start('Where the forward branches cross 1×','E.3   /   Campbell diagram and speed separation')
legend(153,[('Forward 1, 2',teal),('Backward 1, 2',blue),('1× excitation',rust)])
curves=[([(r['rpm']/1000,r[key]/1000) for r in select(camp,200,shaft='Straight')],c,1.8) for key,c in [('F1',teal),('F2',teal),('B1',blue),('B2',blue)]]
plot(175,175,curves+[([(0,0),(54,54)],rust,1.4)],0,54,0,55,[0,10,20,30,40.5,45,54],[0,10,20,30,40,50],'TG200 straight core   /   spin in krpm   •   whirl in thousands of cycles per minute')
cap(404,'The two forward intersections occur at 10,021 and 30,134 rpm with 300 MN/m per bearing. Backward lines show frequency magnitude. The synchronous force rotates forward. The operating range spans 40.5 to 45 krpm.')
y=table(445,['Machine and shaft','F1 rpm','F2 rpm','F3 rpm','Below band¹'],[[str(r['kW'])+'   '+r['shaft'],*[f"{r[t]:,.0f}" for t in ['f1','f2','f3']],f"{100*(1-(r['f1'] if r['shaft']=='PMA' else r['f2'])/(.9*r['N'])):.1f}%"] for r in cross if r['base']==300],[161,80,80,80,102],22,[0,3])
cap(y+18,'¹ At 300s MN/m per bearing, separation = (lower operating speed − nearest lower forward crossing) / lower operating speed. Values above maximum speed are mathematical roots. No overspeed operation is proposed.')
panel(698,'Support sensitivity','At 100s to 600s MN/m the smallest lower-side separation is 24.1% for the straight core and 13.3% for the stepped core. The previous 15% objective is a project preference. A response criterion requires measured damping and unbalance.')
start('A clearance challenge at resonance','E.4   /   Synchronous forced response')
y=body(154,'Place 1 g mm of unbalance (10⁻⁶ kg m) at the impeller or at the PMA stack centre. Use bearing stiffness 300s MN/m and direct damping 500s or 2,000s N s/m per support. These are deliberately varied inputs. The output is peak radial displacement at the forcing station relative to a rigid foundation.')
rows=[]
for k in (200,400):
 for kind,case in [('Straight','F1'),('Straight','F2'),('PMA','F1')]:
  q=select(response,k,shaft=kind,base=300,case=case)
  band=select(response,k,shaft=kind,base=300,case='band')
  rows.append([f'{k}   {kind}   {case}',f"{q[0]['rpm']:,.0f}",*[f"{r['source_um']:.1f}" for r in q],f"{max(r['source_um'] for r in band):.3f}"])
y=table(y,['Dwell case','Speed rpm','Low c, µm','High c, µm','Band max µm'],rows,[149,78,87,89,100],24,[0,3])
cap(y+17,'Band maximum spans both damping choices and 101 speeds from 90 to 100% of nominal. Dwell entries use the full equations at the undamped crossing. They do not locate a damped peak or simulate passage through it.')
body(y+73,'#An explicit falsification test','At 10,021 rpm, 809 µm exceeds the TG200 compressor cold radial gap of 471 µm. With four times the damping the response falls to 202 µm. For the low-damping model the linear cold-gap intersection is 471/809 ≈ 0.58 g mm. Contact would invalidate the linear calculation.',
'The cold gap is only a reference. A physical rub check must combine rotor and shroud motion, thermal closure at that instant and phase-dependent runout. The adverse 110% clearance belongs to a different speed. It cannot be subtracted directly from this resonance result.')
panel(698,'Engineering disposition','Appendix F tests prescribed ramps and revised support targets. Measured run-up traces, bearing coefficients and residual unbalance remain necessary. A finite passage and a sustained dwell have different responses.')
start('Torsion across the flexible coupling','E.5   /   Two-inertia sensitivity')
y=body(156,'Treat the core and alternator as two rigid inertias joined by an equivalent torsional spring. Each side receives half the coupling inertia from a uniform annular approximation. Common rotation has zero elastic frequency. Relative twist has one finite natural frequency.',
'=Jred = Jc Jp / (Jc + Jp)          f = √(Kt / Jred) / (2π)')
ln(132,329,465,329,gray,6)
for x,w,n in [(133,62,'Core'),(463,36,'PMA')]:
 box(x-w/2,289,w,80,teal);tx(x,333,n,12,'B',white,.5)
box(199,295,192,62,white)
for j in range(12):ln(199+j*16,329+(-1)**j*10,215+j*16,329-(-1)**j*10,rust,2)
tx(295,303,'Equivalent stiffness Kt',10,'B',rust,.5)
y=table(393,['Unit','Reduced J, kg m²','Kt, kN m/rad','Twist mode, Hz'],[[r['kW'],f"{r['Jred']:.6f}",f"{r['K_Nm_rad']/1000:.2f}",f"{r['Hz']:.1f}"] for r in torsion],[85,139,143,136],22,[1,4])
body(y+28,'Stiffness varies as s³ in these illustrative cases. A once-per-revolution torque harmonic would coincide with the twist mode inside the steady band for effective stiffness of 113–139 kN m/rad on TG200 or 317–392 on TG400. A second-order excitation would shift those stiffness intervals up by a factor of four.')
panel(698,'Interpret the excitation separately','Lateral mass unbalance does not by itself define a torsional forcing spectrum. Measure coupling stiffness and loss, include shaft compliance and obtain generator torque harmonics, electrical faults and controller dynamics before sizing the coupling for fatigue.')
start('Academic review and disposition','E.6   /   Revision C   •   Internal technical assessment')
y=body(154,'The design remains a plausible starting point for further analysis. The revised evidence supports a choice between candidate geometries. It cannot establish service life, burst margin, a safe startup schedule or approval for manufacture.')
y=table(y,['Question','Revision C finding','Disposition'],[
['Bore sampling','R1 edge rises by 13.7 MPa','Corrected on p. 12'],
['Thermal implementation','Closed-form gradient check','Physics still assumed'],
['Shaft choice','Forward crossings favour straight','Provisional'],
['Unbalance at dwell','Response can exceed cold gap','See ramps on p. 33'],
['Twist resonance','Strong stiffness dependence','Measure joint data'],
['Material strength','Single typical forging datum','No life margin']],[147,208,148],26)
body(y+29,'#What an independent examination should require','Define mission cycles and part-specific metal histories. Extract multiaxial stress and strain ranges at fillets, cooling holes and face joints. Evaluate fatigue, creep and overspeed separately with product-form data. The 764 MPa line and the 1.35 blade factor are sensitivity inputs only.',
'For dynamics, compare model frequencies with a suspended-rotor test and support transfer functions. Validate orbits during controlled acceleration. The largest reduced versus full source-amplitude discrepancy at the checked speeds is below 0.32%. This bounds a numerical approximation only.')
for i,(t,url) in enumerate([('NPTEL   /   Rotordynamics, module 10   •   Campbell crossings and shaft elements','https://archive.nptel.ac.in/content/storage2/courses/112103024/module10/lec2/5.html'),('NPTEL   /   Rotordynamics, module 2   •   Synchronous forcing and whirl','https://archive.nptel.ac.in/content/storage2/courses/112103024/module2/lec2/1.html')]):
 y=635+22*i;tx(46,y,t,10,'B',teal);pdf.linkURL(url,(46,842-y-4,545,842-y+11))
panel(698,'Reproduction and scope','Run dynamics.py for the steady checks and follow structural/README.md for the complete build. Appendix E supersedes the stationary speed interpretation in Revision B. The B drawings and mass ledger remain the geometric reference. This review is internal.')
assert page==30
import validate_sweep as sw
start('Passing through resonance','F.1   /   Revision D   •   Startup and shutdown')
body(154,'The earlier 809 µm calculation holds TG200 at resonance long enough for vibration to build. A rotor accelerating through the same speed can leave before it reaches that amplitude. This study asks how much of the available gap the shaft orbit consumes during a prescribed speed change.',
'#Speed and loading histories','Use a half-cosine rise from rest to rated speed over 12 s. Reverse the profile over 24 s for shutdown. Append a 0.5 s hold at the final speed. The startup begins at rest. Shutdown begins with the synchronous solution at rated speed. The runs are independent. No measured speed histories were available.',
'=Ω(t) = Ωrated [1 − cos(πt/T)] / 2       0 ≤ t ≤ T   (start)',
'Apply 1 g mm per core wheel and at the alternator midplane on TG200. The TG400 input is 4 g mm per plane, from the assumed mass and eccentricity scaling s³ × s. Solve the planes separately and sum their displacement magnitudes at every time step. This bounds any fixed relative phases in the linear model.',
'#Rotating coordinates','Let q and v be the inertial displacement and velocity expressed in the rotating frame. With mass-normalised modes and e mapping each unbalance plane, integrate the two equations below using implicit midpoint steps. The unbalance includes tangential acceleration.',
'=dq/dt = v − iΩq      •      dv/dt = −Kq − Cv + iΩ(G − I)v + eU(Ω² − iα)',
'Here α = dΩ/dt. The gyroscopic matrix varies with speed. The model neglects additional acceleration-dependent tilt moments and lateral coupling between modules.')
panel(698,'Scope of the simulation','Speeds are prescribed. The calculations do not determine starter torque, combustion stability or emergency braking. The sensitivity study varies duration. It does not cover a stalled start or indefinite dwell.')
start('Selecting bearing support targets','F.2   /   Constrained parameter search')
y=body(155,'For each module minimise the largest ratio of orbit radius to available gap over stations, times and ramp directions. Reject a candidate if its adjacent undamped forward crossings are less than 15% outside either edge of the 90–100% operating band at 0.8, 1.0 or 1.2 times its stiffness.',
'Test 30, 40, 50, 60, 80, 100, 125, 150, 200 and 300 MN/m against 0.5, 1, 2, 4, 6, 8 and 10 kN s/m. Multiply both lists by s for TG400. Each point represents two identical, isotropic supports per module. The 280 pairs each receive a startup and shutdown calculation.')
y=table(y,['Unit','K, MN/m','c, kN s/m','Lower rpm','Upper rpm','Min. sep.'],[[f"{p['kW']:.0f}  {p['module']}",f"{p['K_MNm']:.2f}",f"{p['C_Nsm']/1000:.2f}",f"{p['lower_rpm']:,.0f}",f"{p['upper_rpm']:,.0f}",f"{p['sep_pct']:.1f}%"] for p in sw.picks],[99,74,83,83,83,81],26,[0,2])
cap(y+18,'Each listed coefficient applies to one support. Crossing speeds use nominal stiffness. Separation uses the least favourable stiffness tested. Upper roots are mathematical values beyond rated speed.')
body(y+72,'#Why these combinations prevail','Softer supports allow lateral motion at the dampers. Their damping can then remove more energy from a bending mode. Further softening brings the next forward crossing too close to the operating range. The chosen PMA has less than one percentage point above the screening requirement.',
'The best sampled damping is the largest tested. This is a bounded grid result. Physical damping depends on oil state, preload, motion and frequency. The targets apply to the assembled bearing, damper and housing.')
panel(698,'Provisional hardware choice','Retain the rolling bearings and evaluate compliant carriers with separate damping elements. Measure complex dynamic stiffness at both supports before choosing a damper geometry. No supplier capability or weight change is assumed.')
start('Orbit reduction in both directions','F.3   /   Time-domain results')
legend(156,[('Prior settings',rust),('Selected supports',teal)])
def tracecurve(spec,direction):
 arr=sw.subset(sw.hist,kW=200,module='Core',station='R1',config=spec,ramp=direction)
 return [(r['t'],r['orbit_um']) for r in arr]
for y,dr,limit in [(173,'start',12.5),(368,'stop',24.5)]:
 plot(y,121,[(tracecurve('prior',dr),rust,1.35),(tracecurve('selected',dr),teal,1.6)],0,limit,0,85,[0,2,4,6,8,10,12] if dr=='start' else [0,4,8,12,16,20,24],[0,20,40,60,80],('Startup' if dr=='start' else 'Shutdown')+' time, s    /    TG200 R1 radial envelope, µm')
body(558,'The TG200 first turbine wheel reaches 7.44 µm near 9,577 rpm on acceleration and 7.79 µm near 9,099 rpm on deceleration. Both peaks lie close to the selected 9,231 rpm first crossing. The shift with direction reflects the time needed to build and dissipate vibration.')
panel(698,'How to read these curves','Each line samples the displacement bound every 50 ms and includes the exact sampled maximum and minimum-clearance instant. The solver uses 0.25 ms. The prior comparison uses 300s MN/m and 500s N s/m, with the same multi-plane disturbance as the selected case.')
start('Peak motion and remaining clearance','F.4   /   Nominal schedules')
def transient_group(p,d,c):
 return sw.subset(sw.nom,kW=p['kW'],module=p['module'],ramp=d,config=c)
rr=[]
for p in sw.picks:
 for d in ['start','stop']:
  old,new=[transient_group(p,d,c) for c in ['prior','selected']]
  peak=lambda g:sw.largest(g,'peak_um')
  rr.append([f"{p['kW']:.0f}  {p['module']}  {d}",f"{peak(old):.2f}",f"{peak(new):.2f}",f"{100*(1-peak(new)/peak(old)):.1f}%",f"{sw.least(new,'min_um'):.1f}",f"{max(sw.largest(new,t) for t in ['front_N','aft_N']):.1f}"])
y=table(154,['Module / ramp','Prior µm','New µm','Reduction','Gap µm','Force N'],rr,[132,74,73,83,71,70],25,[1,5])
cap(y+20,'Prior and new columns show the largest orbit bound across the module. Gap is the minimum remaining clearance with the selected supports. Force is the largest single-support dynamic reaction bound, excluding static load.')
body(y+77,'#Building a clearance at every step','Evaluate the four core wheel centres and both ends of the rigid PMA stack. The PMA includes tilt over half the stack length. For each core station start with the adverse gap on page 14. Recover the spin-dependent part at the instantaneous speed fraction f. Uniform temperature and differential-growth terms stay at the adverse values.',
'=g(t) = gadverse + (1.21 − f²) δspin − sag − orbit(t)',
'The elastic term combines the spin-only disc displacement and the nominal blade stretch. Compute gravity sag from the static beam under 1 g and subtract its magnitude. For the PMA use the radial stator-to-sleeve gap of 1.0s mm, reserving 0.20s mm for growth and 0.08s mm for eccentricity before sag and motion.')
panel(698,'Why orbit reduction differs from gap gain','The highest vibration occurs near a critical speed. In the selected core the smallest gap occurs at rated speed, where centrifugal growth is larger. Softer supports also increase sag. A lower orbit therefore need not increase the minimum gap on every ramp.')
start('How close does the rotor come?','F.5   /   Adverse cases and thermal sensitivity')
y=body(154,'Double every unbalance input. Combine three stiffness multipliers (0.8, 1.0, 1.2), two damping multipliers (0.7, 1.3) and three duration pairs (6/12, 12/24 and 24/48 s). The 144 individual ramps include both modules and both machines. Take the smallest remaining clearance for each station across both directions.')
margins=[]
for n in ['C','R1','R2','R3','PM-F','PM-A']:
 def low(k,t):return sw.least(sw.subset(sw.bounds,kW=k,station=n),t)
 margins.append([n,*[f"{low(k,'stress_um'):.1f}" for k in (200,400)],*[f"{low(k,'extra100K_um'):.1f}" if n[0]!='P' else '—' for k in (200,400)]])
y=table(y,['Station','TG200 µm','TG400 µm','200 cooler µm','400 cooler µm'],margins,[75,95,95,119,119],26,[0,3])
cap(y+20,'Cooler columns impose another 100 K reduction in stationary core temperature at fixed rotor growth, beyond the original 50 K debit. PMA thermal reserve is treated separately. PM-F and PM-A denote stack ends.')
body(y+77,'#Thermal uncertainty changes the limiting component','At the original temperature assumptions the impeller controls, with 161 and 223 µm left. Holding rotor growth fixed and subtracting αRtip × 100 K shifts the minimum to R3. Its remaining gap falls to 25.7 and 31.8 µm. A further 16.4 or 14.3 K of differential cooling in that model would consume the remainder.',
'The worst core orbit bounds are 28.3 and 47.6 µm. The largest single-support dynamic forces across the adverse runs reach 175 and 487 N across the two modules. These values exclude external manoeuvres, misalignment and coupled housing response.')
panel(698,'Conditional clearance result','No sampled envelope reaches zero under the tested assumptions. The temperature offsets are sensitivity cases. A thermal network or measured rotor and shroud histories must establish the actual transient clearance.')
start('What the calculations establish','F.6   /   Numerical validation and release criteria')
y=body(154,'A separate test holds the selected rotor at each low forward crossing for five seconds, starting with zero displacement and velocity. Compare the forcing-plane envelope at the final instant with a direct full-matrix harmonic solution using all input planes. The PMA check uses the centre of its stack.')
y=table(y,['Unit','Hold rpm','Harmonic µm','Integrated µm','Difference'],[[f"{r['kW']:.0f}  {r['module']}",f"{r['rpm']:,.0f}",f"{r['harmonic_um']:.4f}",f"{r['held_um']:.4f}",f"{r['difference_pct']:.3f}%"] for r in sw.dwell],[99,86,109,112,97],23)
body(y+29,'#Time step and modal convergence','The search used eight modes and 1 ms steps. Final ramps used twelve modes and 0.25 ms. Halving that step changed the selected station peaks by less than 0.00002 µm. Increasing to sixteen modes changed them by less than 0.003 µm. The adverse sweeps use ten modes and 0.5 ms. These comparisons address numerical error only.',
'#Before freezing the bearing design','Identify the hot and cold support matrices from forced-response tests. Measure residual unbalance, axial and radial runout, casing motion and shroud temperatures. Replay measured ramps with a coupled housing model and compare relative shaft orbits, bearing reactions and the clearance uncertainty at every seal and blade row.')
tx(46,664,'Method context   /   Dyrobes, Time Transient Analysis',10,'B',teal)
pdf.linkURL('https://dyrobes.com/help1800/Rotor/html/dyro9qht.htm',(46,172,390,193))
panel(698,'Revision D disposition','Adopt the page 32 targets for development. Retain the drawn cold gaps pending thermal and rig evidence. The calculation assumes a rigid stationary reference, linear isotropic supports and continuous speed passages. It cannot certify rub-free hardware.')
assert page==36
finish()
