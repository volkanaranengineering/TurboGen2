"""TG200 Revision 4.2 = Revision 4.1 core + Revision 4 systems + corrections of the design errors found in the report review. Writes TG200-core-r4.2.json, TG200-systems-r4.2.json, changes-r4.2.json."""
import json,sys
from pathlib import Path
H=Path(__file__).resolve().parents[1];R=H.parent;sys.path.insert(0,str(H/'scripts'))
import overspeed_r4_2 as ov,checks_r4_2 as ck,performance_r4_2 as pf
def main():
    speed=ov.worst()
    pf.use_inlet_loss(True);perf=pf.summary();chk=ck.all_checks()
    d=json.load(open(R/'turbogen2-design-r4.1-core/TG200-core-r4.1.json'));s=json.load(open(R/'turbogen2-design-r4-externals/TG200-systems-r4.json'))
    d['revision']='Design Revision 4.2, core machine';d['replaces']='turbogen2-design-r4.1-core'
    for r in d['turbine_rows']:
        if r['row'][0]=='R':r['material']='MAR-M 247 LC (CM 247 LC class), directionally solidified along the span, HIP, solid'
    d['turbine_blades']=dict(casting='directionally solidified, grain direction within 15 degrees of the span; nozzle rings and dome stay equiaxed',mass_limit_g=dict(R1=18.5,R2=23.0,R3=29.7),note='aerofoil, platform and root of one blade; the containment ring is sized for these')
    d['containment_ring'].update(steps=[dict(x=[675.,713.],thickness=7.),dict(x=[713.,769.],thickness=8.),dict(x=[769.,825.],thickness=9.)],note='sized by an energy estimate for one blade with platform and root, at the mass drawn, at 105% speed; carries the nozzle and shroud hooks; needs impact analysis and test')
    d['tip_shrouds'].update(stage_3='HAYNES 230 ring')
    b=d['bearings'];b['core_cages']=dict(front=dict(bars=16,bar_width=3.4,slot_length=16.5,thickness=2.2,corner_radius=3,stiffness_MN_m=40),aft=dict(bars=15,bar_width=3.5,slot_length=16.5,thickness=2.2,corner_radius=3,stiffness_MN_m=39.5),note='the cages drawn until Revision 4.1 had bars 5.6 to 6.4 wide: about 82 MN/m by FE, twice the design value, which would lift the second critical speed towards the running range',slots_x_from_bearing=[7.5,24.],flange_starts_at=24.,bar_stress_at_0_15_mm_stop_MPa=910)
    b['cage_stiffness_N_m']['pma']=14.6e6
    b['pma']['open']='bearing maker to confirm preload and life'
    b['pma'].update(locating='rear bearing (x 236) locates the rotor, next to the coupling; front outer race slides in its cage under a wave spring, 150 N, solid stops at +-0.5 mm (see pma_support.axial)',spring_preload_N=150.,coupling_axial_stiffness_max_N_mm=60.)
    b['pma_support']=dict(cage=dict(count=2,material='AISI 4340, AMS 6414, 1,100 MPa yield',same_part_front_and_rear=True,land_id=62.,land_od=66.4,land_u=[-14.,8.5],land_note='66.4 outside from u -11 to 7 with a 1.5 wide groove, 1 deep, at u -8.5 to -7: damper land u -7 to 7 is one piece, short lip u -11 to -8.5 seals the feed groove; 65.8 outside from u -14 to -11',bars=16,bar_width=2.3,bar_thickness=1.6,bar_inner_dia=62.,slot_length=13.,slot_u=[8.5,21.5],corner_radius=1.,flange_u=[21.5,25.],flange_od=94.,flange_bolts='8 x M4 countersunk, flush, on 82 mm PCD, A-286',stiffness_MN_m=14.6,u='mm from the bearing centre, away from the stator on both sides'),
      damper=dict(land_dia=66.4,length=14.,radial_clearance=.06,clearance_tolerance=.01,end_seals='none on the outboard end; close lip behind the feed groove inboard',oil='fed at the inboard end through one 1.5 mm hole in the sleeve into the groove at u -8.5 to -7; no groove in the land'),
      sleeve=dict(count=2,material='AISI 4340',inner_dia=66.52,outer_dia=69.6,x_from_bearing_u=[-11.,7.],fit='shrink fit in the aluminium end bell, so the clearance does not open with heat'),
      axial=dict(shoulder='both cages: integral shoulder at u 7 to 8.5, 57 mm bore, outboard of the outer race',ring_nut='M64 x 0.75 in the inboard end of the cage, u -13.5 to -9.5, bore 52, locked; fitted with bearing and cage as a cartridge before it goes on the shaft, slid in from outside',rear='locating: 2.5 mm spacer ring (u -9.5 to -7) between nut and outer race, race clamped against the shoulder',front='floating: wave spring in place of the spacer, pushes the outer race outwards with 150 N; race slides, cage set 0.5 mm outboard by a shim so the shoulder is one stop, spring solid height the other, 0.5 mm each way',orientation='contact angles so that the spring load closes both bearings; bearing maker to confirm'),
      end_bell=dict(bore=69.6,wall_outer_dia=75.6,front_plate_x=[10.5,15.5],rear_plate_x=[250.5,255.5],rear_flange_seat_x=257.5,front_flange_seat_x=10.5,gap_to_end_winding_mm=8.7),
      room='front: cage flange x 7.0 to 10.5, front cover x 2.5 to 6, recessed 1.5 mm on the inside from radius 32 to 48, so 2.5 mm to the flush screws. Rear: flange x 257.5 to 261, cone starts at x 262 at radius 97. Oil galleries must end at radius 48 and continue as a drilling in the end bell; tool check needed')
    c=d['combustor'];c['pilots']=dict(count=16,orifice_mm=.20,why='16 equal pilots leave excitation only at 16, 32, ... per turn. Eight pilots gave 8, 16 and 24 per turn, and 24 meets the first edge mode of the second rotor near 43,400 rpm',flow='same total flow as 8 x 0.28 mm',screen='last-chance screen, 40 micrometre, no bypass, about 10 cm2, in the pilot feed pipe after the staging valve and one 75 micrometre screen in each pilot inlet; the main filter has a bypass, so its opening is latched as a fault and needs service before the next start',open='coking test of the 0.20 mm holes')
    L=chk['liner_cooling'];c['outer_liner_cooling']=dict(type='film slots with metering holes, ribs on the cold side, coating on the hot side',slot_exit_x=[509.,536.,562.,592.],slot_height=1.5,skirt=dict(length=6.,thickness=.8,material='HAYNES 230'),holes=dict(per_slot=120,dia=1.6,x='3.5 ahead of each slot exit'),ribs=dict(height=.4,width=.4,pitch=4.,x=[498.,612.],side='cold side'),dilution_holes='outer 16 x %.1f mm at x 572, inner 16 x %.1f mm at x 578'%(L['holes_16_per_row_mm']['outer_dilution'],L['holes_16_per_row_mm']['inner_dilution']),igniters='x 518 (was 515), clock 45 and 225, each in its own 9 mm hole in the outer liner, midway between two primary holes, so no cold jet blows over the spark',primary_holes='outer 16 x %.1f mm at x 518 (moved 3 mm aft, 3.5 mm behind the first slot exit), inner 16 x %.1f mm at x 524'%(L['holes_16_per_row_mm']['outer_primary'],L['holes_16_per_row_mm']['inner_primary']),primary_rows_clock='both primary rows (outer and inner) turned half a pitch, 11.25 deg: holes midway between the injectors, facing each other; dilution rows in line with the injectors',hole_count_note='16 per row instead of 24: no 24 per turn pattern on the gas. Total hole area unchanged; the slots take their air from the outer dilution row',air_share_pct=L['air_total_pct'],metal_C='about %d to %d in the primary zone'%(min(v['ribs, heat transfer x 1.5'] for v in L['outer_liner_metal_C'].values()),max(v['ribs, heat transfer x 1.5'] for v in L['outer_liner_metal_C'].values())),without_ribs_C='about %d to %d'%(min(v['smooth cold side'] for v in L['outer_liner_metal_C'].values()),max(v['smooth cold side'] for v in L['outer_liner_metal_C'].values())),open='hand method; flow split, exit temperature pattern, relight and wall temperature need combustor analysis and a rig test')
    c['inner_liner_cooling']='coating only, no slots: about 815 to 865 C by the same method'
    d['combustor']['igniter_x']=518.
    d['impeller_shroud_lining']=dict(material='aluminium-silicon with polyester, sprayed abradable',thickness=1.0,where='along the whole blade path and on to radius 109, past the impeller exit, in a 1.0 mm recess, gas surface and 0.47 mm clearance unchanged; shroud 0.5 mm thicker on its back there, so 3.0 mm of titanium remains',largest_rub_mm=.5,why='a titanium impeller must not rub on the titanium shroud: titanium fire',limit='air up to 239 C against about 325 C for the coating class; maker to confirm',rule='lining must stay thicker than the largest possible rub')
    d['exhaust_temperature_limit']=dict(continuous_C=650,why='rear frame and exhaust are Inconel 718; mean exit gas is %d C rated and %d C with the turbine 6 points worse'%(perf['rated']['mean_gas_C']['exit'],perf['turbine_6_points_worse']['mean_gas_C']['exit']),effect='a worn engine is power limited near the 20,000 ft hot corner')
    d['critical_parts']['shaft_failure']='front and rear speed compared and rear acceleration watched; worst peak over 55 points 112 percent with either fast trip, about 117 percent on the 105 percent trip alone, 122 percent if both valves are slow as well'
    d['critical_parts'].setdefault('note_r4_2','with every speed protection but one failed and a slow valve, the parted turbine reaches %.0f%%'%speed['revision_4_2']['shaft parted, speed trip only, slow valve']['value'])
    d['checks_r4_1']['superseded']='mean_gas_C and liner_metal_C: use checks_r4_2'
    d['performance_r4_2']=perf;d['checks_r4_2']=chk;d['overspeed_r4_2']=speed
    # systems
    s['revision']='Design Revision 4.2';s['builds_on']='Design Revision 4 externals. Placement, brackets and routes unchanged except the items in changes-r4.2.json'
    p=s['protection_logic'];p['trips'][0]='105% at the front or rear'
    p['trips'].append('acceleration of the rear (turbine) end above 47% of rated speed per second for 10 ms')
    p['acceleration_basis']='largest acceleration after load or coupling loss %.0f%%/s, parted core shaft up to %.0f%%/s. At low power a parted shaft may stay below 47%%/s. A surge with the load off can reach about 40%%/s; the 3%% difference and 105%% trips cover it'%(speed['revision_4_2']['a_coupling']['value'],speed['revision_4_2']['a_shaft']['value'])
    p['units']='overspeed unit: 105% at either end, rear acceleration, lost signals, from its own three rear and three front signals. Controller: 3% difference between its own front speed coils and the isolated, buffered repeat of the rear signals, and 105%. So a hidden fault in one unit leaves one fast trip and a speed trip. The three rear probes are common to both; loss of two of them cuts fuel'
    p['trips'][1]='3% of rated speed between front and rear (controller)'
    p['arming']=p['arming'].replace('The 107% trip','The 105% trip').replace('The difference and lost-signal trips','The difference, acceleration and lost-signal trips')
    p['valve_time']='command to fuel stopped at most 100 ms. The stop test times each valve, alternating; more than 120 ms blocks the next start, so a slow valve cannot stay hidden'
    p['tests'].append('at each stop: closing time of the valve that closes first is measured')
    def walk(o):
        if isinstance(o,dict):return {k:walk(v) for k,v in o.items()}
        if isinstance(o,list):return [walk(v) for v in o]
        return o.replace('at 107% at either end','at 105% at either end, at rear acceleration above 47%/s') if isinstance(o,str) else o
    s=walk(s)
    s['model_notes'][0]='Pilot manifold: second ring beside the main one, 16 outlets, one pilot tip in every injector'
    s['mass']['note_r4_2']='Design budget from Revision 4, not updated: Revision 4.2 additions are not in these items or the total. Use the parts list for the dry mass: 178.1 kg, weighed in the 3D model (turbogen2-bom-r4.2)'
    for q in s['components']:
        if q['tag']=='overspeed_unit':q['spec']='2 out of 3 speed vote, own power, own series switch in the supply of each shut-off valve; opens both at 105% at either end, at rear acceleration above 47%/s and, whenever fuel is on, at loss of two signals at one end. The 3% difference trip is in the controller'
    for x in s['sensors']:
        if x['tag'] in('VA2','TB2'):x['x']=236.
        if x['tag']=='RP':x.update(x=266.,clock_deg=[225],at='foot on the alternator rear end plate outside the cage flange, radius 49 to 61, arm at x 264 to 268 to the alternator-side coupling hub, 1.5 mm gap',target='four-pole magnet ring in the alternator-side coupling hub, Sm2Co17 at radius 22 to 26, rim x 263 to 269 and radius 21 to 27, in line with the poles of the alternator rotor; hub keyed or marked so that it fits in one position only',open='ring is concept only, held in a non-magnetic Inconel 718 rim with a non-magnetic gap to the AISI 4340 hub at both sides: check holding at 120% speed, field at the sensor and hub balance')
        if x['tag']=='IV':x['range']='0 to 600 V; phase currents +/-1,200 A'
    for l in s['lines']:
        if l['tag']=='oil_feed_alternator_front':l['points']=[[q[0],24. if q[1]==20. else q[1],q[2]] for q in l['points']]
        if l['tag']=='oil_feed_alternator_rear':l['points']=[[236. if q[0]==238. else q[0],*q[1:]] for q in l['points']]
    for l in s['lines']:
        if l['tag'].startswith('ignition_lead'):l['points']=[[518. if q[0]==515. else q[0],*q[1:]] for q in l['points']]
    s['pilot_screen']=dict(place='straight pilot pipe right behind the staging valve, x 420 to 456, y 200, z -343',body_dia=20,access='two pipe nuts, from below')
    for q in s['components']:
        if q['tag']=='converter':q['spec']+='; input 250 to 500 V continuous, 600 V for 100 ms, to be confirmed by a bus transient analysis'
    s['electrical_supply'].update(battery_kJ=chk['battery_28V'],battery_Wh_at_70pct_usable=chk['battery_28V']['Wh_at_70pct_usable'],battery_choice='250 Wh; 165 Wh if the oil tank is heated from ground power. Capacity at -45 C must be checked with the cell maker')
    f=s['results']['fuel'];f.update(pilot_nozzles=16,pilot_orifice_mm=.20)
    s['results']['protection_r4_2']=dict(replaces='overspeed and shaft_break in results.protection, which hold for 20,000 ft ISA+20 only',worst_over_55_points=speed['revision_4_2'])
    s['results']['electrical_load_r4_2']=dict(added_W=dict(P2_probe_heaters=80.),total_W=s['results']['electrical_load_total_W']+80,peak_W=s['results']['electrical_load_peak_W']+80)
    s['items_for_blade_analysis']=['16 pilots: no 8 or 24 per turn. 16 per turn is %.0f%% or more from every rotor mode in the full-power range on the beam model'%min(chk['blade_orders'][k]['nearest_gap_pct_with_16_pilots'] for k in('R2','R3')),'Five exhaust struts: 5 per turn is about 5% from the second rotor first mode, 3 and 4 per turn about 14% and 10% from the third rotor first mode. The beam model may be 10% wrong: 3D blade FE needed before casting tools are made','Rotor 1: 48 per turn is about 5% from its first edge mode, weak order']
    ch=dict(revision='4.2',label='Design Revision 4.2',approved='project owner, 2026-12-27',
      geometry=[dict(part='containment_ring',change='inside diameter 232 unchanged; thickness 7 / 8 / 9 instead of 6 / 7 / 8.5 at the same x steps; the seats in the turbine case follow'),
       dict(part='cage_f, cage_a',change='spring bars 3.4 wide (front, 16 bars) and 3.5 wide (aft, 15 bars) instead of 5.6 and 6.4: wider slots from 7.5 to 24 mm from the bearing centre, corner radius 3; flange starts at 24. Rear probe slots stay centred'),
       dict(part='pma_cage_f, pma_cage_a (new)',change='bearings.pma_support.cage'),dict(part='pma_damper_sleeves (new)',change='bearings.pma_support.sleeve'),
       dict(part='pma_cage_bolts (new)',change='8 x M4 countersunk each end'),dict(part='pma_end_bells',change='bore 69.6, wall to 75.6 outside; rear plate gets a 2 mm seat pad at x 257.5; front cover recessed 1.5 mm inside, radius 32 to 48'),dict(part='oil_galleries',change='inner end at radius 48 so the cage flange fits'),
       dict(part='pma_ring_nuts, pma_wave_spring, pma_spacer (new)',change='bearings.pma_support.axial'),
       dict(part='injector, pilot_rail',change='a pilot tip (0.20 mm) in all 16 injectors; the pilot ring has 16 outlets'),
       dict(part='liner_outer',change='four slots with skirts, 480 metering holes 1.6 mm, cold-side ribs, 16 primary holes 11.0 at x 518 (was 515), turned 11.25 degrees to sit between the injectors, two 9 mm igniter holes and 16 dilution holes 12.9 instead of 24 each'),
       dict(part='liner_inner',change='16 primary holes 8.6, turned 11.25 degrees, and 16 dilution holes 12.2 instead of 24 each'),
       dict(part='igniters, their bosses and leads',change='x 518 instead of 515, own 9 mm hole in the outer liner, midway between two primary holes'),
       dict(part='rotor angle sensor RP',change='clock 225, foot at radius 49 to 61, arm at x 264 to 268 down to radius 28.5; new target ring in the coupling hub'),
       dict(part='pilot_screen (new)',change='40 micrometre screen in the pilot feed pipe'),
       dict(part='shroud',change='1.0 mm recess in the blade path, back 0.5 mm thicker there'),dict(part='shroud_lining (new)',change='1.0 mm abradable lining, to radius 109'),
       dict(part='alternator rear bearing sensors and oil feed',change='x 236 instead of 238'),
       dict(part='oil_feed_alternator_front',change='runs at y 24 instead of 20: 5.4 mm to the rear feed, 5.0 mm to the front scavenge pipe')],
      materials={'blade1, blade2, blade3':'MAR-M 247 LC directionally solidified, 8,540 kg/m3','tip_shroud3':'HAYNES 230, 8,970 kg/m3','shroud_lining':'aluminium-silicon polyester, about 1,800 kg/m3 (assumed)'},
      parts_list=['blades: DS casting. Ask Doncasters first and CPP (formerly GF Casting Solutions Novazzano) second; PBS only for equiaxed parts','GF Casting Solutions Novazzano is now CPP','AISI 4340: voestalpine BOHLER first, Aubert & Duval second; Liberty Speciality Steels removed (reported in liquidation)','pilot manifold tube in Inconel 625: AMS 5581 tube, not AMS 5599 sheet','2219-T87 deck: order as T87 plate and sheet, not AMS 4031 (annealed)','28 V battery 250 Wh (not in dry mass)','phase current sensors +/-1,200 A; converter input 500 V, 600 V for 100 ms'],
      not_changed=['drum, impeller, nozzles','placement and routes outside, except the rear alternator oil feed','TG400'])
    for n,o in(('TG200-core-r4.2.json',d),('TG200-systems-r4.2.json',s),('changes-r4.2.json',ch)):json.dump(o,open(H/n,'w'),indent=1,default=float)
    print(json.dumps(chk['blade_creep']['R1']),c['outer_liner_cooling']['metal_C'],c['outer_liner_cooling']['without_ribs_C'],s['items_for_blade_analysis'][0],p['acceleration_basis'],perf['rated']['mean_gas_C'],sep='\n')
if __name__=='__main__':main()
