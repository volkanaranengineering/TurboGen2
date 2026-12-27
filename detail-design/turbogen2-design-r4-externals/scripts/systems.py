"""Component list, positions, ports, lines and sensors for both machines. TG200 values in mm; TG400 = TG200 x 1.41421 unless a part has its own size.
Axes: x aft from the front face, y left, z up. Clock angle in degrees from +y toward +z."""
from math import *
S2=sqrt(2)
# tag, name, system, shape, centre, size (box: x,y,z; cyl: dia,length), axis, mass200, mass exponent on power ratio, TG400 size ('s' scales, 'f' fixed, or tuple), fireproof, mount, function/spec, reference
C=[]
def c(tag,name,sysm,shape,centre,size,axis,m,e,s4,fire,mount,spec,ref=''):C.append(dict(tag=tag,name=name,system=sysm,shape=shape,centre=centre,size=size,axis=axis,m=m,e=e,s4=s4,fireproof=fire,mount=mount,spec=spec,ref=ref))
# --- oil
c('oil_tank','Oil tank','oil','box',(109,0,-282),(210,180,140),None,2.3,.8,(250,214,170),True,'four struts to the inlet cowl','{tank_internal_L:.1f} L stainless, {oil_fill_L:.1f} L oil, deaerator, heater, level and temperature sensor')
c('oil_pump','Oil pump pack','oil','cyl',(350,-65,-275),(80,210),'x',3.4,.8,'s',True,'cooler rails','electric; 1 pressure and 4 scavenge gerotor elements on one shaft; {pump_rpm:.0f} rpm','Parker electric lubrication and scavenge pump family')
c('oil_filter','Oil filter','oil','cyl',(305,15,-262),(60,120),'x',.6,.8,'s',True,'cooler rails','10 micron absolute, bypass 2.5 bar, warning at 1.7 bar')
c('oil_cooler','Oil to coolant cooler','oil','box',(345,82,-285),(200,62,100),None,1.6,1,'s',True,'cooler rails','stacked plate, {heat_kW:.1f} kW, thermostatic bypass')
c('vent_separator','Air and oil separator','oil','cyl',(130,136,-290),(80,130),'x',.8,.8,'s',True,'oil tank','cyclone and coalescing element, {vent_air:.0f} L/min of air at 20,000 ft; assumed oil loss 2 g per m3 of air')
c('fire_bottle','Fire extinguisher bottle','fire','cyl',(160,-150,-265),(90,150),'x',1.7,.8,'s',False,'cooler rails','one shot, outlets in the hot section and in the forward zone near the fuel and oil parts; 0.5 kg of agent on TG200 is a first estimate, quantity, split and agent open')
c('fuel_inlet_valve','Upstream fuel shut-off valve','fuel','cyl',(440,20,-325),(44,70),'x',.6,.4,'s',True,'cooler rails','motor-driven ball valve, stays where it is without power; closed by the fire command, ahead of every other fuel part')
c('fuel_heater','Oil to fuel heater','fuel','box',(420,20,-262),(90,56,56),None,.5,1,'s',True,'cooler rails','keeps fuel above 0 C ahead of the filter')
# --- fuel
c('fuel_filter','Fuel filter','fuel','cyl',(400,185,-262),(56,90),'x',.45,.8,'s',True,'cooler rails, clear of the hot case','10 micron absolute, bypass, blockage warning')
c('fuel_pump','Fuel metering pump','fuel','cyl',(290,185,-262),(62,100),'x',1.6,.8,'s',True,'cooler rails, clear of the hot case','electric gear pump, speed-controlled; {design_flow_kg_h:.0f} kg/h at {pump_discharge_bar_g:.0f} bar, relief 20 bar','Parker smart fuel metering pump (larger), Cascon UAV metering pumps (smaller)')
c('flow_meter','Fuel flow meter','fuel','cyl',(275,200,-330),(30,70),'x',.25,.5,'s',True,'cooler rails','turbine type, temperature corrected','FTI onboard turbine meters')
c('fuel_valves','Shut-off and staging block','fuel','box',(372,200,-330),(84,30,67),None,1.05,.6,'s',True,'cooler rails, clear of the hot case','two spring-closed shut-off valves in series, each with one coil fed through two switches in series (controller, overspeed unit), one staging valve; closes in 25 ms. The 1.5 bar pressurising valve is a separate body in the main fuel pipe ahead of the bulkhead','CIRCOR V4000 class')
# --- air
c('bleed_valve','Handling bleed valve','air','cyl',(412,-228,0),(56,70),'x',.7,1,'s',False,'compressor case','{bleed_mm} mm, spring-open, for starting and surge protection; outlet ducted overboard by the aircraft, air up to 238 C','Parker handling bleed valve (type, larger)')
c('anti_ice_valve','Inlet anti-ice valve','air','cyl',(420,-215,62),(40,60),'x',.35,1,'s',False,'compressor case','{ice_mm} mm, spring-closed')
# --- cooling
c('coolant_pump','Coolant pump','cooling','cyl',(72,-150,-146),(74,110),'x',1.3,.8,'s',False,'inlet cowl, lower right','{coolant_flow_L_min:.0f} L/min at {loop_dp_total_bar:.2f} bar','Pierburg CWA100-2 class, one size larger')
c('coolant_tank','Coolant reservoir','cooling','box',(200,-202,-37),(84,60,104),None,.35,1,'s',False,'inlet cowl, right side','{res_L} L, 1.0 bar cap, level switch')
c('radiator','Radiator module','cooling','box',(195,0,-464.5),(580,350,45),None,6.7,1,(820.24,495,45),False,'aircraft structure; reference position','aluminium core {core}, own air duct')
c('fan_1','Radiator fan 1','cooling','cyl',(50,0,-522),(280,70),'z',2.3,.9,'s',False,'radiator shroud','two fans share {total_m3_h:.0f} m3/h at {static_Pa:.0f} Pa')
c('fan_2','Radiator fan 2','cooling','cyl',(340,0,-522),(280,70),'z',2.3,.9,'s',False,'radiator shroud','as fan 1')
# --- control and electrical
c('controller','Engine controller, two channels','control','box',(121.5,203,0),(175,60,230),None,3.0,0,'f',False,'inlet cowl, left side','two independent channels in one housing, one 28 V feed each')
c('overspeed_unit','Independent overspeed unit','control','box',(90,153,166),(90,70,80),None,.5,0,'f',False,'inlet cowl, upper left','2 out of 3 speed vote, own power, own series switch in the supply of each shut-off valve; opens both at 107% at either end and, whenever fuel is on, at 3% difference between front and rear speed or loss of two signals at one end')
c('exciter_1','Ignition exciter 1','ignition','box',(62,-157,147),(84,70,34),None,.64,0,'f',False,'inlet cowl, upper right','1.4 J stored, 28 V','Champion CH92133')
c('exciter_2','Ignition exciter 2','ignition','box',(62,-153,185),(84,70,34),None,.64,0,'f',False,'inlet cowl, upper right','1.4 J stored, 28 V','Champion CH92133')
c('converter','28 V power converter','electrical','box',(75,0,270),(130,180,50),None,2.6,.85,'s',False,'rectifier frame','{dcdc_kW:.1f} kW, from the main bus; two outputs isolated from the bus and from each other')
c('brake_unit','Brake resistor and chopper','electrical','box',(75,0,205),(130,180,50),None,2.8,1,'s',False,'rectifier frame','{brake_kW:.0f} kW peak, {brake_kJ:.0f} kJ, coolant cooled')
c('contactor_box','Main contactors and fuse','electrical','box',(275,-177,176.5),(180,100,85),None,3.1,.3,'f',False,'rectifier frame, below the rectifier','two 600 A contactors, {contactor_V}, fuse, precharge, current sensors','{contactor_ref}')
SCALE_LINES=True
# lines: tag, system, OD, wall, material, fireproof, points
L=[]
def l(tag,sysm,od,w,mat,fire,pts):L.append(dict(tag=tag,system=sysm,od=od,wall=w,material=mat,fireproof=fire,points=pts))
ss,al='321 stainless','6061 aluminium'
l('oil_tank_to_pump','oil',14,.9,ss,True,[(214,-65,-320),(230,-65,-320),(230,-65,-275),(245,-65,-275)])
l('oil_pump_to_filter','oil',10,.9,ss,True,[(262,-26,-262),(262,-15,-262)])
l('oil_filter_to_heater','oil',10,.9,ss,True,[(365,15,-262),(375,18,-262)])
l('oil_heater_to_cooler','oil',10,.9,ss,True,[(440,48,-250),(440,51,-250)])
l('oil_feed_core_front','oil',8,.9,ss,True,[(245,75,-240),(230,75,-240),(230,75,-196),(230,12,-196),(333,12,-196),(333,12,-168.1)])
l('oil_feed_alternator_rear','oil',8,.9,ss,True,[(238,12,-196),(238,0,-190),(238,0,-90)])
l('oil_feed_alternator_front','oil',8,.9,ss,True,[(230,20,-196),(52,20,-196),(52,0,-185),(52,0,-90)])
l('oil_feed_core_aft','oil',8,.9,ss,True,[(270,113,-240),(270,126,-240),(862,126,-240),(862,0,-240),(862,0,-58.1)])
l('oil_scavenge_alternator_front','oil',10,.9,ss,True,[(66,0,-90),(66,0,-180),(66,-12,-200),(300,-12,-200),(300,-124,-200),(300,-124,-275),(300,-105,-275)])
l('oil_scavenge_alternator_rear','oil',10,.9,ss,True,[(222,0,-90),(222,0,-174),(222,-30,-180),(222,-126,-180),(330,-126,-180),(330,-126,-275),(330,-105,-275)])
l('oil_scavenge_core_front','oil',10,.9,ss,True,[(325.5,-12,-168.1),(325.5,-12,-188),(351,-12,-208),(351,-124,-208),(368,-124,-208),(368,-124,-275),(368,-105,-275)])
l('oil_scavenge_core_aft','oil',12,.9,ss,True,[(877,0,-58.1),(877,0,-256),(877,126,-256),(380,126,-256),(380,126,-350),(380,-60,-350),(380,-60,-315)])
l('oil_scavenge_return','oil',14,.9,ss,True,[(245,-40,-300),(222,-40,-300),(214,-40,-300)])
l('buffer_air_aft','air',6,.7,ss,False,[(477,93.4,-162.2),(477,103,-180),(477,103,-272),(477,126,-272),(890,126,-272),(878,204.5,-66.4),(878,55.2,-17.9)])
l('buffer_air_front','air',6,.7,ss,False,[(477,-93.4,-162.2),(477,-101,-185),(362,-101,-185),(362,-30,-185),(342,-30,-185),(342,-30,-168.1)])
l('vent_core_front','oil',12,.8,ss,True,[(330,155.1,-50.4),(330,167,-54.3),(351,165,-150),(351,146,-185),(351,146,-307)])
l('vent_core_aft','oil',12,.8,ss,True,[(862,55.2,-17.9),(862,218.7,-71.1),(873,146,-297),(195,146,-310)])
l('vent_tank','oil',12,.8,ss,True,[(109,90,-225),(109,136,-225),(109,136,-250)])
l('vent_drain','oil',8,.9,ss,True,[(109,107.4,-318),(109,90,-318)])
l('vent_overboard','oil',14,.8,ss,True,[(65,136,-290),(30,136,-290),(30,230,-290)])
l('extinguisher','fire',8,.9,ss,True,[(235,-150,-265),(462,-150,-265),(462,-182,-114),(516,-182,-114),(516,-168.7,-105.6)])
l('extinguisher_forward','fire',8,.9,ss,True,[(400,-150,-265),(400,-150,-368),(400,130,-368)])
l('fuel_from_aircraft','fuel',12,.9,ss,True,[(530,20,-325),(475,20,-325)])
l('fuel_inlet','fuel',12,.9,ss,True,[(405,20,-325),(398,20,-325),(398,20,-290)])
l('fuel_heater_to_filter','fuel',12,.9,ss,True,[(465,35,-280),(477,35,-287),(477,185,-287),(477,185,-262),(445,185,-262)])
l('fuel_filter_to_pump','fuel',12,.9,ss,True,[(355,185,-262),(340,185,-262)])
l('fuel_pump_to_meter','fuel',8,.9,ss,True,[(240,200,-262),(226,200,-262),(226,200,-330),(240,200,-330)])
l('fuel_meter_to_valves','fuel',8,.9,ss,True,[(310,200,-330),(330,200,-330)])
l('fuel_feed_main','fuel',8,.9,ss,True,[(414,200,-318),(452,200,-318),(452,226,-200),(452,220,0),(500.1,220,0),(500.1,199.1,0)])
l('fuel_feed_pilot','fuel',6,.9,ss,True,[(414,200,-343),(468,200,-343),(468,226,-200),(468,217.7,-32),(506.6,217.7,-32),(506.6,199.1,-32)])
l('bleed_neck','air',25,1.,ss,False,[(469,-194.1,0),(469,-228,0),(447,-228,0)])
l('bleed_discharge','air',25,1.,ss,False,[(392,-256,0),(392,-290,0)])
l('anti_ice_supply','air',10,.7,ss,False,[(469,-223,12.2),(469,-215,62),(450,-215,62)])
l('anti_ice_feed','air',10,.7,ss,False,[(390,-215,62),(376,-209,50),(-29.9,-209,50),(-29.9,-171.9,44)])
l('coolant_radiator_to_pump','cooling',22,1.5,al,False,[(60,-162,-442),(60,-162,-200),(60,-150,-183)])
l('coolant_pump_to_rectifier','cooling',22,1.5,al,False,[(110,-152,-107),(138,-183,-85),(138,-183,228),(138,-154,228)])
l('coolant_rectifier_to_converter','cooling',22,1.5,al,False,[(138,112,228),(114,112,228),(114,112,270),(114,90,270)])
l('coolant_converter_to_brake','cooling',22,1.5,al,False,[(30,90,270),(30,114,270),(30,114,205),(30,90,205)])
l('coolant_brake_to_alternator','cooling',22,1.5,al,False,[(62,-75,180),(62,-106,146),(62,-53,73)])
l('coolant_alternator_to_cooler','cooling',22,1.5,al,False,[(225,86,-28),(225,190,-62),(225,190,-150),(225,104,-215),(225,104,-310),(245,86,-310)])
l('coolant_cooler_to_radiator','cooling',22,1.5,al,False,[(445,83,-315),(468,83,-315),(468,83,-392),(468,162,-392),(60,162,-392),(60,162,-442)])
l('coolant_fill','cooling',12,1.,al,False,[(200,-202,-89),(200,-202,-106),(100,-202,-125),(100,-183,-135)])
l('ignition_lead_1','ignition',7,0,'shielded cable',True,[(515,-150.7,-150.7),(515,-157,-157),(420,-157,-157),(345,-200,-240),(263,-228,-240),(263,-228,75),(125,-206,75),(118,-206,147),(80,-206,147),(80,-192.1,147)])
l('ignition_lead_2','ignition',7,0,'shielded cable',True,[(515,150.7,150.7),(515,157,157),(473,157,157),(455,157,208),(155,157,208),(155,-150,208),(80,-150,208),(80,-150,202)])
l('main_harness','control',12,0,'shielded cable',True,[(209.6,203,78),(224,203,78),(300,205,90),(380,205,90),(930,205,90),(930,154,56)])
# pressure tubes to the controller, 2.4 bore, routes from the 3D model
l('p3_tube_a','control',4,.8,ss,True,[(477,99.5,172.3),(477,108,187),(440,205,132),(300,224,100),(230,224,42),(209.1,224,42)])
l('p3_tube_b','control',4,.8,ss,True,[(477,-99.5,172.3),(477,-105,181.9),(466,-100,209.5),(466,120,209.5),(400,150,180),(240,186,48),(209.1,186,48)])
l('p2_tube_a','control',4,.8,ss,True,[(322,-150.2,54.7),(322,-174,63),(322,-112,146),(322,-60,190),(322,60,190),(322,165,100),(240,210,10),(209.1,210,10)])
l('p2_tube_b','control',4,.8,ss,True,[(322,-41.4,-154.5),(322,-46,-172),(322,-110,-145),(322,-178,-60),(340,-184,0),(340,-176,64),(340,-121,128),(340,-108,148),(340,-60,194),(340,60,194),(340,160,100),(240,190,8),(209.1,190,8)])
# ends that follow parts which do not scale, TG400 points in TG200 scale
P400=dict(oil_tank_to_pump=[(197.4,-65,-320),(230,-65,-320),(230,-65,-275),(245,-65,-275)],
 oil_scavenge_return=[(245,-40,-300),(222,-40,-300),(197.4,-40,-300)],
 vent_tank=[(109,75.7,-234.9),(109,136,-234.9),(109,136,-250)],
 vent_drain=[(109,107.4,-318),(109,75.7,-318)],
 ignition_lead_1=[(515,-150.7,-150.7),(515,-157,-157),(420,-157,-157),(345,-200,-240),(263,-228,-240),(263,-228,75),(125,-206,75),(118,-206,147),(80,-206,147),(80,-181.8,147)],
 ignition_lead_2=[(515,150.7,150.7),(515,157,157),(473,157,157),(455,157,208),(155,157,208),(155,-150,208),(80,-150,208),(80,-150,197)],
 main_harness=[(183.9,203,78),(224,203,78),(300,205,90),(380,205,90),(930,205,90),(930,154,56)],
 p3_tube_a=[(477,99.5,172.3),(477,108,187),(440,205,132),(300,224,100),(230,224,42),(183.4,224,42)],
 p3_tube_b=[(477,-99.5,172.3),(477,-105,181.9),(466,-100,209.5),(466,120,209.5),(400,150,180),(240,186,48),(183.4,186,48)],
 p2_tube_a=[(322,-150.2,54.7),(322,-174,63),(322,-112,146),(322,-60,190),(322,60,190),(322,165,100),(240,210,10),(183.4,210,10)],
 p2_tube_b=[(322,-41.4,-154.5),(322,-46,-172),(322,-110,-145),(322,-178,-60),(340,-184,0),(340,-176,64),(340,-121,128),(340,-108,148),(340,-60,194),(340,60,194),(340,160,100),(240,190,8),(183.4,190,8)])
# sensors: tag, measures, count, type, range, x, clock list, radius or component, signal, users, mass each g
N=[]
def n(tag,what,cnt,typ,rng,x,clock,at,use,mass,ref=''):N.append(dict(tag=tag,measures=what,count=cnt,type=typ,range=rng,x=x,clock_deg=clock,at=at,used_by=use,mass_g=mass,ref=ref))
n('NS','Core front speed',3,'variable reluctance, two coils each, 6-tooth wheel on the core half of the coupling','0 to 125% speed (5.6 kHz)',315.5,[0,240,300],'coupling','controller (coil 1), overspeed unit (coil 2)',45,'Honeywell VRS high temperature: 40-70 kHz, up to 205-230 C')
n('NR','Core rear speed',3,'variable reluctance, one coil each, 3.6 mm mineral-insulated stem, coil in the last 12 mm at the tip; six slots in the 8 mm wide rear lock nut','0 to 125% speed (5.6 kHz)',874.2,[54,126,198],'turbine rear frame','overspeed unit, 2 out of 3 vote; isolated repeat to the controller',45,'made to order: coil estimated at 190 to 240 C, above the 205 to 230 C of standard types, so a ceramic-insulated coil is specified')
n('RP','Rotor angle for starting',1,'triple Hall sensor','one turn',246,[210],'alternator rear end bell','rectifier/starter',30)
n('EGT','Exhaust temperature',6,'type K, two junctions each','-50 to 1,100 C',940,[20,80,140,200,260,320],'exhaust duct','controller A and B: limit, light-off, spread',60)
n('T3','Compressor exit temperature',2,'type K','-50 to 400 C',477,[315,330],'compressor case','controller A, B',30)
n('P3','Compressor exit pressure, steady',2,'piezoresistive, each on its own 2.4 mm bore tube','0 to 7 bar abs',477,[60,120],'two separate taps in the top half of the compressor case, sensors in the controller','controller A (tap 60), B (tap 120): fuel limit in acceleration, start fuel, case pressure limit',40)
n('P3F','Compressor exit pressure, fast',1,'silicon-on-insulator, up to 538 C, 12 mm passage','0 to 7 bar abs, up to 2 kHz used',477,[105],'compressor case, screwed in','controller A and B: surge detection, opens the bleed valve',20,'Kulite XTEH-10L-190 (M), 100 psi range')
n('P2','Compressor inlet total pressure',2,'differential to ambient, piezoresistive, each on its own electrically heated pitot head (about 40 W)','-10 to +10 kPa against P0',322,[160,255],'contraction ring of the inlet, sensors in the controller','controller A, B: corrected speed, blocked duct or ice',40)
n('IC','Ice at the inlet',1,'optical or vibrating probe, 28 V','ice from about 0.3 mm',0,[160],'inlet shell, flush with the inner wall','controller: opens the anti-ice valve',250,'New Avionics Ice*Meister 9732 (type)')
n('TL','Inlet front lip and nose dome temperature',2,'platinum resistance','-60 to 250 C',-19,[],'one in the front lip, one in the nose dome','controller: proves the anti-ice heat, overheat',15)
n('TY','Air temperature near the fuel parts',2,'platinum resistance','-60 to 200 C',330,[],'cooler rails beside the fuel pump and the valve block','controller: 85 C limit, also after shutdown',15)
n('T1','Inlet air temperature',2,'platinum resistance','-60 to 80 C',330,[105,310],'inlet case','controller A, B',30)
n('P0','Ambient pressure',2,'piezoresistive','0.3 to 1.2 bar abs',None,[],'controller','controller A, B',0)
n('VF','Vibration, core front bearing',2,'piezoelectric charge','10 Hz to 5 kHz',296,[60,120],'structural cone, ahead of the hub ring','controller: warning and trip',20,'PCB 357B01, up to 260 C')
n('VR','Vibration, core aft bearing',2,'piezoelectric charge, 480 C class','10 Hz to 5 kHz',[857,862],[54,324],'turbine rear frame','controller: warning and trip',40,'type to be selected; PCB 357B01 stops at 260 C')
for i,x in enumerate((32,238)):n(f'VA{i+1}','Vibration, alternator '+('front','rear')[i]+' bearing',1,'piezoelectric','10 Hz to 5 kHz',x,[60 if x==32 else 70],'end bell','controller: warning',15,'PCB 357B01')
for i,x in enumerate((32,238,330,862)):n(f'TB{i+1}','Bearing outer ring temperature, '+('alternator front','alternator rear','core front','core aft')[i],1,'platinum resistance, two elements','-60 to 250 C',x,[{32:45,238:60,330:198,862:40}[x]],'bearing housing','controller',20)
n('TS','Scavenge oil temperature',2,'platinum resistance','-60 to 250 C',None,[],'core front and core aft scavenge ports at the pump','controller: early seal or bearing failure',25)
n('PO','Oil supply pressure',2,'piezoresistive','0 to 7 bar',None,[],'after the oil cooler','controller A, B: start permit, shutdown',80,'Kulite ETMT-712 (with temperature element)')
n('DO','Oil filter pressure difference',1,'switch with indicator','warning at 1.7 bar',None,[],'oil filter','controller',60)
n('LO','Oil level and temperature',1,'capacitive with resistance element','0 to 100%',None,[],'oil tank','controller',120)
n('CH','Metal particles in oil',1,'magnetic chip detector, burn-off','particles above about 0.4 mm',None,[],'common scavenge return','controller: maintenance',110,'Eaton Tedeco Zapper')
n('FF','Fuel flow',1,'turbine meter','8 to 150 kg/h (TG400 16 to 300)',None,[],'after the fuel pump','controller A, B',0)
n('PF','Fuel pressure: inlet and manifold',2,'piezoresistive','0 to 25 bar',None,[],'pump inlet; shut-off block','controller',80)
n('TF','Fuel temperature',1,'platinum resistance','-60 to 150 C',None,[],'after the fuel heater','controller',25)
n('DF','Fuel filter pressure difference',1,'switch with indicator','warning at 0.35 bar',None,[],'fuel filter','controller',60)
n('VP','Valve position',5,'proximity switch','open or closed',None,[],'both shut-off valves, upstream shut-off valve, bleed valve, anti-ice valve','controller',15)
n('TC','Coolant temperature',2,'platinum resistance','-60 to 150 C',None,[],'radiator outlet; alternator outlet','controller',25)
n('LC','Coolant level',1,'float switch','low',None,[],'reservoir','controller',20)
n('TW','Winding temperature',6,'platinum resistance','-60 to 250 C',215,[],'stator end winding, two per phase','controller, rectifier',5)
n('IV','Bus voltage and current, phase currents',7,'isolated Hall and dividers','TG200: 0 to 500 V, +/-800 A; TG400: 0 to 1,000 V, +/-800 A',None,[],'rectifier and contactor box','rectifier, controller',20)
n('PH','Aft bearing housing pressure',1,'piezoresistive on a tube','0 to 1.5 bar abs',None,[],'aft vent line at the separator','controller: blocked vent or worn seal',60)
n('FF2','Fire detection, forward zone',2,'thermal loop','alarm at 200 C',300,[],'cooler rails near the fuel parts, and above the oil units','controller, aircraft',150)
n('FD','Fire detection',2,'thermal loop','alarm at 350 C',560,[],'inside the fire shroud, x 560 and 800','controller, aircraft',150)
# actuators: tag, name, drive, fail state
A=[('Fuel metering pump','28 V brushless motor, two windings','stops, fuel stops'),
 ('Shut-off valve 1','28 V solenoid, energised to stay open; controller switch and overspeed unit switch in series','closes'),('Shut-off valve 2','28 V solenoid, energised to stay open; its own controller switch and overspeed unit switch in series','closes'),
 ('Upstream fuel shut-off valve','28 V motor, aircraft fire command','stays in position'),
 ('Fuel staging valve','28 V solenoid','closes: pilots only'),('Handling bleed valve','28 V solenoid with compressor-air piston','opens'),
 ('Inlet anti-ice valve','28 V solenoid','closes; the controller then reports no ice protection'),('Oil pump pack','28 V brushless motor, two windings','oil stops: controlled shutdown'),
 ('Coolant pump','28 V brushless motor','cooling stops: load reduced, then shutdown'),('Radiator fans, two','28 V brushless motors','one fan left: load reduced on the ground'),
 ('Rectifier used as starter','main bus','no start'),('Brake chopper','rectifier, 5 ms','stays off: fuel cut takes over'),
 ('Main contactors, two','28 V coils','open')]
LUMP=[('Pilot and main manifolds, 16 injectors, drain valve','fuel',3.6,1.),('Oil lines and fittings','oil',1.3,1.),('Fuel lines and fittings','fuel',.6,.8),('Air ducts and lines','air',.6,1.),
 ('Coolant lines and hoses','cooling',1.3,1.),('Housing drains, forward fire tray, extinguisher nozzles','fire',.8,1.),('Oil tank heater, 300 W','oil',.2,.8),('Fuel line sleeves and heat shield','fuel',.4,1.),('Air inlet: two ducts, plenum, seals','air',None,None),('Radiator shroud','cooling',1.0,1.),('Harness and connectors','control',3.2,.4),('Igniters and leads','ignition',.7,0.),('Brackets','structure',2.0,1.)]
