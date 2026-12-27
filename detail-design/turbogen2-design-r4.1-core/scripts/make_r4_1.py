"""TG200 Revision 4.1 = Revision 3 core machine + approved bearing, hot-part and bolt changes. Writes TG200-core-r4.1.json and changes-r4.1.json."""
import json
from pathlib import Path
H=Path(__file__).resolve().parents[1];d=json.load(open(H.parent/'turbogen2-design-r3-core/TG200-core-r3.json'))
d['revision']='Design Revision 4.1, core machine';d['replaces']='turbogen2-design-r3-core (TG200 only)'
for r in d['turbine_rows']:
    if r['row'][0]=='V': r['build']='cast in one piece with its half-ring, 17 vanes per half'
p=d['bearings']['pma'];p.update(bore=35,od=62,width=14,type='15 degree angular contact, hybrid, same part as the core bearings',
  shoulder='shaft shoulder 41 mm diameter, 3 mm wide, on the stack side of each inner race; M35 lock nut with key washer on the outer side',
  seat_x=[[15.0,54.0],[214.0,253.0]],open='preload spring and which bearing locates the rotor are still to be designed')
d['alternator']['shaft']=dict(bore=14.4,journals=[dict(x=[0,15],od=32),dict(x=[15,54],od=35),dict(x=[39,42],od=41,note='shoulder'),dict(x=[214,253],od=35),dict(x=[226,229],od=41,note='shoulder'),dict(x=[253,290],od=32,note='coupling seat, unchanged')],
  locknuts=[dict(x=[17,22],thread='M35',od=47),dict(x=[246,251],thread='M35',od=47)],note='yoke 32 to 70 between x 54 and 214 unchanged, one piece with the shaft')
d['combustor']['materials']=dict(outer_liner='HAYNES 230 sheet, 1 mm, thermal barrier coating on the hot side',inner_liner='HAYNES 230 sheet, 1 mm, thermal barrier coating on the hot side',dome='HASTELLOY X investment casting',cases='Inconel 718, unchanged',liner_pins='Inconel 718')
d['combustor']['outer_liner_cooling']='required, not yet designed: film cooling effectiveness of at least 0.4 in the primary zone. The drawn liner has no cooling holes'
d['nozzle_rings']='all three cast in MAR-M 247 in one piece with their vanes, as two half-rings each, split at the horizontal line, dowelled, with sheet seals; first row cored for cooling; turbine case split on the same line'
d['tip_shrouds']=dict(stage_1='HAYNES 230 ring',stage_2='HAYNES 230 ring',stage_3='Inconel 718 ring',note='running clearance to be recalculated for the new expansion')
d['bolts']=dict(stretch_bolts='2 x M16, Inconel 718 bar, preload 745 MPa, 72 percent of yield; solid film lubricant in the titanium thread, no silver or cadmium plating on titanium',
  drum_flange='12 x M5, Inconel 718, preload 599 MPa, 58 percent of yield, silver-plated nuts',
  split_line='14 x M4, Waspaloy',turbine_flange='24 x M4, Waspaloy',exhaust_flange='24 x M4, Waspaloy, small 12-point flange head at most 7.4 mm diameter and no washer, because the room between duct and flange edge is 7.6 mm',
  burner_flange='30 x M5, A-286',inner_case_screws='12 x M4, A-286',inlet_flange='24 x M5, A-286',cage='20 x M4, A-286',alternator_cover='16 x M5, A-286',cone_front='16 x M5, A-286',
  cone_core_end='15 x M5 fitted shank screws, A-286 cold worked, at least 900 MPa yield',coupling='8 x M4, A-286')
d['checks_r4_1']=dict(script='scripts/checks_r4_1.py',alternator_critical_speeds_of_rated=[.404,.666,2.332],before=[.406,.675,2.246],added_shaft_mass_kg=.114,bearing_speed='45,000 of 53,000 rpm (85 percent) for the FAG HCB7007-C-T-P4S with oil',
  oil_heat='unchanged: the oil budget already used 35 mm bearings for the alternator',
  liner_metal_C=dict(outer_plain=[992,1070],outer_film_0_4_and_coating=[925,982],inner_plain=[825,852],inner_film_0_4_and_coating=[760,768],note='hottest-gas point and sea-level cold day; hand method, primary zone'),
  mean_gas_C=dict(nozzle_1=[925,1016],nozzle_2=[774,864],nozzle_3=[660,751],exit=[561,653],note='rated, and with the turbine 6 points worse; hot streaks 140 to 160 more at nozzle 1'))
d['mass_note']='dry_mass_kg is the early parametric estimate. For the working mass use the bill of materials, turbogen2-bom-r4.1'
json.dump(d,open(H/'TG200-core-r4.1.json','w'),indent=1)
M=lambda m,rho:dict(material=m,density_kg_m3=rho)
c=dict(revision='4.1',label='Design Revision 4.1',approved='2026-12-27',
 geometry=[dict(part='pma_shaft',change='seats 32 to 35 mm: outside diameter 32 for x 0 to 15, 35 for x 15 to 54, yoke unchanged, 35 for x 214 to 253, 32 for x 253 to 290; shoulders 41 mm diameter at x 39 to 42 and 226 to 229; lock nuts inside 35, outside 47, same x (17 to 22, 246 to 251)'),
  dict(part='pma_brg_f_*, pma_brg_a_*',change='bore 35 instead of 32; outside 62, width 14 and centres x 32 and 236 unchanged; 11 balls as drawn on the core bearings'),
  dict(part='coupling',change='none: its hub stays on 32 mm. Do not take the hub bore from the new bearing seat')],
 materials={'liner_outer':M('HAYNES 230',8970),'liner_inner':M('HAYNES 230',8970),'burner_dome':M('HASTELLOY X',8220),
  **{f'nozzle_ring{i}':dict(**M('MAR-M 247',8540),title=f'Stage {i} nozzle half-ring, cast in one piece with its vanes') for i in(1,2,3)},
  'tip_shroud1':M('HAYNES 230',8970),'tip_shroud2':M('HAYNES 230',8970),
  'stretch_bolts':M('Inconel 718',8220),'flange_bolts':M('Inconel 718',8220),'liner_pins':M('Inconel 718',8220),
  **{k:M('Waspaloy',8190) for k in('split_bolts','turbine_bolts','exhaust_bolts')},
  **{k:M('A-286',7940) for k in('barrel_bolts','inner_case_screws','inlet_bolts','cage_bolts','pma_bolts','cone_bolts','coupling_bolts')}},
 label_corrections={'containment_ring':M('Inconel 718',8220),'box_struts':M('Ti-6Al-4V',4430),'front_ring':M('Ti-6Al-4V',4430),'deck_posts':M('Ti-6Al-4V',4430),'longerons':M('Ti-6Al-4V',4430),'upper_deck':M('2219-T87',2840),'aft_base_plate':M('2219-T87',2840),'exciter_2_bracket':M('2219-T87',2840)},
 exhaust_bolts='M4 with a small flange head; the drawn outline (3.7 scale, 7.4 mm washer) already matches, only the name changes',
 not_changed=['turbine drum, blades, impeller','exhaust duct and all cases stay Inconel 718','tip shroud 3 stays Inconel 718','TG400'])
json.dump(c,open(H/'changes-r4.1.json','w'),indent=1)
