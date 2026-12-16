from pdfstyle import *
import pdfstyle as sty
from pathlib import Path
rows=read('comparison.csv');g=rows[:105];sea=g[2];hot=g[-1]
def chart(y,series,lo,hi,label,axis='Altitude, thousand ft'):
 sub(y,label)
 graph(77,y+30,460,125,[([(r['ft']/1000,r[key]) for r in g if r['isa']==0],col) for key,col in series],lo,hi,20,2)
 text(310,y+186,axis,9,'B',gray,'center')
def link(y,label,url):
 text(38,y,label,10.5,'B',blue);sty.pdf.linkURL(url,(38,H-y-3,548,H-y+11))
def legend(y):
 for x,s,c in [(45,'Previous',orange),(170,'Refined',teal),(300,'Low-flow sensitivity',blue)]:
  line(x,y,x+22,y,c,2);text(x+30,y+3,s,10,'B',c)
document('Refinement','Impeller and diffuser optimization','AERODYNAMIC REFINEMENT')
start('01   /   Results','Less shock loss and better recovery','At rated DC power the refined compressors reduce modeled fuel use by 0.82–1.16% across the matched grid. Both sizes retain the three-stage cooled turbine maps and original speed schedule.')
metric(154,0,'1.13% less fuel','Sea level ISA   /   both machines')
metric(154,1,'0.91% less fuel','20,000 ft ISA +20 °C   /   both machines')
sub(266,'Rated fuel consumption in kg/h')
table(284,['Unit','Condition','Previous','Refined','Saving','DC kW'],[
 [f"TG{int(r['kW'])}",'Sea ISA' if not r['ft'] else '20,000 ft +20',f"{r['prev']:.3f}",f"{r['fuel']:.3f}",f"{r['saving']:.2f}%",int(r['kW'])] for r in [rows[i] for i in (2,104,107,209)]],[72,117,90,88,84,68],25,10.6,(1,3))
para(435,'The baseline is the first titanium compressor study in compressor/. At the hot ceiling, predicted compressor efficiency rises from 78.68% to 80.32%. The diffuser static recovery coefficient rises from 0.347 to 0.369. Impeller discharge remains transonic.')
sub(521,'What limits confidence')
para(548,'Keeping the earlier diffuser loss coefficient reduces the predicted sea-level fuel benefit to 0.12%. Most of the nominal saving therefore depends on pressure recovery that has yet to be measured.')
para(610,'The minimum steady combined margin to a calculated pressure peak is 23.24%. An alternative low-flow curvature reduces it to 7.89%. The minimum pressure-only separation is just 1.12%.')
note(696,'Decision','Advance the 18° impeller to detailed flow and stress analysis. Withhold hardware surge clearance and performance guarantees pending measured speed lines, loss data and rotor substantiation.')
start('02   /   Geometry','Impeller and vaneless diffuser','The search retained Ti-6Al-4V, 15 main blades plus 15 splitters, zero inlet swirl and the earlier impeller outside diameters. TG400 uses √2 times TG200 linear dimensions and 1/√2 times its speed.')
table(151,['Geometry, mm unless shown','Old 200','New 200','Old 400','New 400'],[
 ['Impeller diameter','215.87','215.87','305.28','305.28'],['Inducer shroud','140.87','134.00','199.21','189.50'],['Eye hub','50.00','44.00','70.71','62.23'],['Impeller exit width','9.00','11.00','12.73','15.56'],['Backsweep from radial','10°','18°','10°','18°'],['Diffuser exit width','9.00','12.10','12.73','17.11'],['Diffuser diameter','345.39','345.39','488.45','488.45'],['Running gap','0.30','0.30','0.42','0.42']],[191,82,82,82,82],22,10,(3,4,5))
sub(388,'Why this geometry ranked first')
para(412,'A smaller shroud reduces peripheral speed at the inducer. The smaller hub restores part of the flow area. At the hot match, tip relative Mach falls from 1.135 to 1.115. The hub leaves just 3 mm radial stock over the earlier 38 mm TG200 shaft envelope. Recheck the bore and attachment.')
para(493,'Wider passages reduce radial discharge velocity. Added backsweep reduces absolute swirl and Euler work. Pressure ratio falls from 5.731 to 5.669. Increasing backsweep to 22° in the same geometry missed the design pressure target. The diffuser expands gradually to 1.10 times inlet width.')
sub(592,'Search limits')
para(619,'Of 576 combinations, 237 met the preliminary duty and angle filters. The selected eye and exit width lie at grid boundaries. This is the best sampled solution under similarity, clearance and casing assumptions. Local blade shape, count and slip were held fixed.')
note(700,'Required next check','Discharge angle rises to 74.14° from radial at the hot match. Check vaneless diffuser separation, inducer throat blockage, tip leakage, blade modes and hub stress before adopting this layout.')
start('03   /   Aerodynamics','What the loss indicators measure','Matched points are compared at equal electrical demand. Cold and hot machines share dimensionless results by similarity. All velocities in the map files refer to standard inlet conditions.')
table(151,['Metric','Old sea','New sea','Old hot','New hot'],[
 [name,*[f"{r[p+key]:.4f}" for r in (sea,hot) for p in ('old_','')]] for name,key in [('Tip relative Mach','Mrel'),('Exit absolute Mach','M2'),('Diffuser exit Mach','M3'),('Tip shock loss, %','shock1'),('Exit shock loss, %','shock2'),('Diffuser loss coefficient','loss'),('Static recovery Cp','Cp')]], [191,82,82,82,82],22,10,(4,6))
para(352,'Sea denotes sea level ISA. Hot denotes the +20 °C ceiling. The two shock columns use ideal normal-shock total-pressure loss at local Mach. These are independent severity indicators in different frames. Actual shock strength and spanwise extent require flow-field evidence.')
para(433,'Static recovery Cp = (Ps3 − Ps2) / (Pt2 − Ps2), from impeller discharge to diffuser exit. At all 105 points per size, Cp increases and the sum of the two screening losses decreases. The screening losses are excluded from the energy balance to avoid counting shock penalties twice.')
chart(523,[('old_Cp',orange),('Cp',teal)],.34,.39,'Static pressure recovery at ISA')
text(150,749,'Previous compressor',10,'B',orange);text(342,749,'Refined compressor',10,'B',teal)
start('04   /   Map validation','Calculated pressure peaks and duty','Each compressor map contains 12 corrected speeds from 84% through 106%, with 21 flow positions per line. The low-flow peak search extends below the operating map using the assumed loss model.')
sub(159,'Pressure ratio versus TG200 corrected flow')
def X(w):return 75+459*(w-1.3)/1.43
def Y(v):return 396-208*(v-3)/4
for v in range(3,8):
 line(75,Y(v),534,Y(v));text(65,Y(v)+3,v,9,'R',gray,'right')
for w in (1.4,1.6,1.8,2,2.2,2.4,2.6):text(X(w),412,w,9,'R',gray,'center')
def path(data,c,th=1.2):
 for a,b in zip(data,data[1:]):line(X(a[0]),Y(a[1]),X(b[0]),Y(b[1]),c,th)
mp=read('TG200/compressor.csv')
for i in range(12):path([(v['Wc'],v['PR']) for v in mp[i*21:i*21+21]],'#8CA6B7')
for f,c in [('peaks',orange),('peak_sensitivity',blue)]:path([(x['Wc'],x['PR']) for x in read('TG200/'+f+'.csv')],c,2)
path([(r['w'],r['PR']) for r in g[2::5]],teal,2.8)
text(303,434,'Corrected flow, kg/s   •   multiply by two for TG400',10,'B',gray,'center')
for j,(s,c) in enumerate([('Calculated peak',orange),('Steeper loss peak',blue),('ISA operating line',teal)]):text(65+j*164,458,s,10,'B',c)
para(499,'For each speed the search maximizes pressure ratio over normalized flow q = 0.35 to 1.00. A separate 451-point sweep from 0.55 to 1.00 confirms peak flow within 0.1% and pressure ratio within 0.001% at every speed. Both calculations share the same aerodynamic assumptions.')
para(583,'At each matched speed, margin = 100 × [(PRpeak / PRop) × (Wop / Wpeak) − 1]. W is corrected inlet flow. The previous and refined maps use the same definition. The sensitivity doubles the low-flow penalty from 0.18 to 0.36 in the boundary calculation only.')
note(701,'How to use the T-MATS output','The auxiliary constant-flow lookup has a linear tail for numerical coverage. Exclude this tail, the SPR signal and the Rline edge proxy from stability decisions. The analysis uses equal-speed peaks only.')
start('05   /   Stability','The limiting point is cold sea level','At ISA −20 °C and sea level, the refined line has 21.87% flow separation and only 1.12% pressure separation. Their product in ratio form gives the combined 23.24% result.')
legend(161)
chart(202,[('old_margin',orange),('margin',teal),('stress',blue)],5,32,'Combined peak margin at ISA, %')
table(423,['Condition','Old %','New %','Stress %','Pressure %','Flow %'],[
 [name,*[f'{r[v]:.2f}' for v in ['old_margin','margin','stress','pressure_pct','flow_pct']]] for name,r in zip(['Sea −20','Sea ISA','Sea +20','20k ft −20','20k ft +20'],[g[i] for i in (0,2,4,100,104)])],[120,68,70,79,101,81],22,10,(0,4))
para(590,'Even the closest steady point is 7.27% above the low-flow map edge. This is interpolation headroom. Rotating stall or system surge can occur before a steady pressure maximum. Neither the one-dimensional compressor model nor the load steps predict instability onset.')
note(700,'Validation status','Numerical peak checks are complete. No independent onset measurements were supplied. The repository includes a measured-boundary importer and a blank template for the next validation step.')
start('06   /   Steady comparison','Rated performance by altitude','The steady solver matches shaft work and both flow residuals with T-MATS gas properties. Each machine passed 105 rated conditions at 1,000 ft and 10 °C increments. Selected rows follow.')
table(150,['ft','ISA °C','PRc','PRt','T4 K','200 kg/h','400 kg/h','Saved'],[
 [f"{r['ft']:,.0f}",f"{r['isa']:+.0f}",f"{r['PR']:.3f}",f"{r['PRt']:.3f}",f"{r['T4']:.1f}",f"{r['fuel']:.2f}",f"{rows[i+105]['fuel']:.2f}",f"{r['saving']:.2f}%"] for i,r in enumerate(g) if not r['ft']%5000 and not r['isa']%20],[63,53,57,57,60,78,78,73],21.5,10,(1,14))
para(520,'PRc and PRt denote compressor and turbine total pressure ratios. T4 is the combustor exit before bleed return. TG200 supplies 200 kW at 400 V and TG400 supplies 400 kW at 800 V. At the hot ceiling, electrical efficiency is 23.44% with specific fuel consumption of 358.84 g/kWh.')
sub(605,'Sensitivity to retaining the previous diffuser loss')
f=read('TG200/fixed_results.csv')
table(620,['TG200 kg/h','Previous','Refined','Fixed loss','Fixed saving'],[
 [n,f"{r['prev']:.3f}",f"{r['fuel']:.3f}",f"{f[i]['fuel_kg_h']:.3f}",f"{100*(1-f[i]['fuel_kg_h']/r['prev']):.2f}%"] for i,n,r in [(2,'Sea ISA',sea),(104,'20,000 ft +20',hot)]],[125,92,92,100,110],22)
para(715,'The additional 210 matches hold diffuser loss at 0.214 and retain the new geometry. TG400 scales by two. The much smaller saving makes a diffuser pressure survey a priority.',sz=10.5)
start('07   /   Simulink','Transient response on the new maps','The DC command ramps from 100% to 90% in seconds 1–2 and returns to 100% in seconds 3–4. All 12 T-MATS runs recovered commanded output. Speed error stayed below 0.20% and bus error below 0.042%.')
with open('duty.csv') as fh:duties=list(csv.DictReader(fh))
table(156,['Condition','Old K','New K','Speed %','Margin %','Stress %'],[
 [str(r['kW'])+'  /  '+['Sea −20','Sea ISA','Sea +20','20k −20','20k +20','Hot 1.25 ms'][i%6],*[f"{float(r[v]):.3f}" if v=='rpm_pct' else f"{float(r[v]):.2f}" for v in ('previous','peak','rpm_pct','minimum','stress')]] for i,r in enumerate(duties)],[129,75,75,79,83,78],19.8,9.8,(0,6))
para(440,'Old and new values are peak T4. The last row of each group halves the nominal 2.5 ms step. Peak temperature changes by less than 0.07 K. At cold sea level TG400 reaches the lowest combined margin, 22.40% at 4.3125 s. The alternative peak estimate gives 7.12%.')
sub(520,'TG400 at cold sea level  /  combined margin, %')
tr=read('TG400/0_-20_2.5ms/margins.csv')
graph(75,546,453,85,[([(v['time_s'],v[key]) for v in tr],c) for key,c in [('margin',teal),('stress',blue)]],0,40,10)
text(75,665,'Nominal peak',10,'B',teal);text(215,665,'Steeper loss peak',10,'B',blue);text(465,665,'Time, s',10,'B',gray)
note(701,'Run exceptions','Six inlet tolerance flags persist at cold sea level and both hot-ceiling time steps, up to 0.0082 K and 0.0077 kPa. All cooling, return, map and delivery checks passed. Component power caps are infinite.')
start('08   /   Method','Reproducible assumptions and limits','The code, maps and results are in refined/. Every coefficient below is a study assumption. The external sources provide aerodynamic context and the ideal shock equations.')
sub(157,'Flow, work and losses')
para(184,'For corrected speed fraction s and flow multiplier q, TG200 corrected flow is 2.18 s q kg/s. TG400 doubles it. Eye and exit open areas are 94% and 92%. With zero inlet swirl, Euler work is U × Cu2. Exit swirl Cu2 = 0.91 U − Cm2 tan β. The solver iterates exit density and continuity.')
para(261,'Impeller loss divided by U² is 0.080 + 0.32 gap/b + A(q − 1)² + 0.20 max(Mrel − 1, 0)². A is 0.18 below q = 1 and 1.30 above. The refined diffuser coefficient multiplies (Cm2² + Cu2²)/2. For diameter ratio d, width ratio t and TG200-equivalent inlet width b in mm, the coefficient is')
text(38,333,'0.214 + 0.09 [(d−1)/0.6 × 9/b × 2/(1+t) − 1] + 0.20 (t−1)²',11,'M',teal)
text(38,352,'      + 0.16 [max(M2−1, 0)² − 0.177²]',11,'M',teal)
para(386,'The terms approximate passage friction, width-change loss and transonic loss. The diffuser preserves angular momentum with 96% exit area open. No empirical calibration is implied. The pressure ratio follows from ideal head after losses using cp = 1,004.5 J/kg K and γ = 1.4.')
sub(469,'Scope of the evidence')
para(494,'Meanline screening cannot resolve shocks, stall cells or unsteady compressor and plenum coupling. Compare measured onset flow and pressure at equal corrected speed with rig_check.py. Recheck inlet distortion and thermal clearance on both sizes. Update stress, cooling and inertia before release.')
link(593,'NASA Glenn  /  Normal shock relations','https://www.grc.nasa.gov/www/BGH/normal.html')
link(620,'NASA  /  Galvas, centrifugal compressor off-design prediction','https://ntrs.nasa.gov/api/citations/19740001912/downloads/19740001912.pdf')
link(647,'Experimental study on surge inception in a centrifugal compressor','https://www.jstage.jst.go.jp/article/ijfms/2/4/2_4_409/_article/-char/en')
note(700,'Engineering record','The companion design history traces each major choice. The tutorial covers project setup, governing equations, map installation, model execution and the validation workflow.')
sty.pdf.save()
