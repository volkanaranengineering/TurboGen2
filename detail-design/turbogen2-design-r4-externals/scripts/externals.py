"""TG200 externals, Design Revision 4: moves parts and routes of Revision 3 (systems.py) and adds the structure and clamps. TG200 only."""
from math import *
import re
MOVE=dict(  # tag: (centre, size or None, mount)
 exciter_1=((417,-200,-130),(84,34,70),'two insulated posts on the ring of the compressor case'),
 exciter_2=((417,200,136),(84,34,70),'bracket on the left deck beam'),
 overspeed_unit=((110,-207,-30),None,'right longerons'),
 controller=((121.5,203,0),None,'left longerons'),
 converter=((376,-95,289),(180,130,50),'upper deck, own cold plate on top of the brake unit, four glass fibre spacers 4 high between them'),
 brake_unit=((376,-95,235),(180,130,50),'upper deck, own cold plate, under the converter'),
 contactor_box=((376,105,252.5),None,'upper deck; its base is a small cold plate, fed in parallel with the brake plate'),
 coolant_tank=((376,5,262),(84,60,104),'upper deck, highest point of the coolant loop'),
 coolant_pump=((330,-175,-215),None,'lower frame, right rail; pump wheel at the rear end'),
 oil_tank=((109,0,-282),None,'two links to the front ring, two brackets to the lower frame'),
 fire_bottle=((160,-150,-265),None,'clamp on the tank strap and outrigger of the lower frame'))
RECT=dict(tag='rectifier_box',centre=(120,0,255.5),size=(280,320,103),note='same box as before, turned end for end so that the bars still enter 34 to 82 mm from the bar end; base plate z 204 to 216')
arc=lambda x,r,a,b,n:[(x,round(r*cos(radians(a+(b-a)*i/n)),1),round(r*sin(radians(a+(b-a)*i/n)),1)) for i in range(n+1)]
R=dict(
 oil_scavenge_alternator_front=[(66,0,-90),(66,0,-180),(66,-12,-200),(284,-12,-200),(284,-124,-200),(284,-124,-275),(284,-105,-275)],
 oil_scavenge_alternator_rear=[(222,0,-90),(222,0,-174),(222,-30,-180),(222,-126,-180),(310,-126,-180),(310,-126,-275),(310,-105,-275)],
 oil_scavenge_core_front=[(325.5,-12,-168.1),(325.5,-12,-188),(336,-20,-208),(336,-124,-208),(336,-124,-275),(336,-105,-275)],
 oil_scavenge_core_aft=[(877,0,-58.1),(877,0,-252),(877,-122,-252),(362,-122,-252),(362,-122,-275),(362,-105,-275)],
 buffer_air_aft=[(477,93.4,-162.2),(477,102,-180),(477,102,-242),(890,102,-242),(878,204.5,-66.4),(878,55.2,-17.9)],
 vent_core_aft=[(862,55.2,-17.9),(862,218.7,-71.1),(873,126,-225),(480,126,-256),(195,146,-310)],
 vent_core_front=[(330,155.1,-50.4),(330,167,-54.3),(351,165,-150),(351,146,-185),(351,146,-268),(351,135,-280.5)],
 oil_feed_core_aft=[(270,113,-240),(270,126,-240),(453,126,-240),(466,80,-247),(862,80,-247),(862,0,-247),(862,0,-58.1)],
 extinguisher=[(235,-150,-265),(474,-150,-265),(474,-182,-114),(516,-182,-114),(516,-168.7,-105.6)],
 extinguisher_forward=[(400,-150,-265),(400,-150,-204),(400,130,-204)],
 buffer_air_front=[(477,-93.4,-162.2),(477,-101,-185),(348,-101,-185),(342,-30,-185),(342,-30,-168.1)],
 coolant_radiator_to_pump=[(410,-162,-442),(410,-175,-400),(410,-175,-215),(385,-175,-215)],
 coolant_pump_to_brake=[(358,-175,-178),(358,-180,-160),(340,-183,-125),(340,-183,235),(340,-160,235)],
 coolant_converter_to_rectifier=[(310,-160,289),(310,-188,289),(240,-188,216),(240,-160,216)],
 coolant_brake_to_converter=[(440,-160,235),(440,-187,235),(440,-187,289),(440,-160,289)],
 coolant_air_bleed=[(452,-30,304),(452,-8,306),(436,-8,310),(418,-8,310)],
 coolant_rectifier_to_alternator=[(62,-112,204),(62,-112,160),(62,-53,73)],
 coolant_cooler_to_radiator=[(445,83,-315),(468,83,-315),(468,162,-392),(468,162,-442)],
 ignition_lead_1=[(440,-200,-165),(440,-195,-182),(455,-157,-157),(515,-157,-157),(515,-150.7,-150.7)],
 ignition_lead_2=[(459,200,140),(472,200,140),(474,157,157),(515,157,157),(515,150.7,150.7)],
 main_harness=[(209.6,203,82),(232,203,82),(300,205,90),(930,205,90),(930,154,56)],
 harness_b=[(209.6,203,52),(232,203,52),(296,172,74)]+arc(296,186,36,150,6)+[(312,-205,118),(450,-205,118),(470,-205,90),(930,-205,90),(930,-154,56)],
 harness_lower_left=[(209.6,203,-34),(284,208,-34),(284,208,-120),(284,190,-205),(434,190,-205),(434,-40,-205),(434,-65,-235)],
 harness_lower_right=[(296,-161.1,93),(296,-186,0),(296,-186,-100),(296,-178,-175.5)],
 harness_overspeed_valves=[(155,-207,-20),(200,-207,-20),(268,-200,-30)]+arc(268,183,200,310,6)+[(268,222,-188),(352,226,-215),(352,226,-285),(360,205,-296)],
 harness_overspeed_aft=[(155,-207,-50),(176,-207,-50),(192,-207,-85),(930,-207,-85),(930,-154,-56)],
 harness_power=[(286,-60,276),(273,-60,276),(273,172,276),(273,200,200),(262,216,130),(209.6,218,104)],
 harness_battery_overspeed=[(-3,161.5,-103),(5,161.5,-103),(12,163,-114),(20,150,-122),(20,126,-128)]+arc(20,179,314,228,8)+[(20,-126,-128),(20,-165,-116),(20,-207,-62),(64.9,-207,-55)],
 coolant_brake_to_contactor=[(466,-60,234),(477,-60,234),(477,75,234),(466,75,234)],
 coolant_contactor_to_brake=[(466,75,250),(477,75,250),(477,-60,250),(466,-60,250)],
 harness_battery_b=[(-3,175,-100),(7,175,-100),(14,203,-90),(33.9,203,-90)],
 harness_overspeed_supply=[(286,-140,268),(273,-140,268),(273,-170,222),(273,-185,130),(262,-187,60),(200,-190,0),(155,-190,0)],
 p3_tube_a=[(477,99.5,172.3),(477,101.5,175.8),(477,165,119),(262,165,119),(240,176,106),(209.1,190,92)],
 p3_tube_b=[(478,-99.5,172.3)]+arc(478,213,120,60,6)+arc(478,210.5,50,42,1)+[(478,170,132),(262,170,132),(240,179,121),(209.1,188,110)],
 p2_tube_a=[(322,-150.2,54.7),(322,-176,63)]+arc(322,188,145,4,7)+[(240,202,6),(209.1,204,4)],
 p2_tube_b=[(322,-41.4,-154.5),(322,-45,-168),(310,-80,-155)]+arc(310,181,235,160,6)+arc(310,188,145,10,8)+[(240,196,26),(209.1,200,24)])
NEW=dict(coolant_brake_to_converter='cooling',coolant_air_bleed='cooling',harness_battery_b='control',harness_battery_overspeed='control',coolant_brake_to_contactor='cooling',coolant_contactor_to_brake='cooling',harness_overspeed_supply='control',coolant_pump_to_brake='cooling',coolant_converter_to_rectifier='cooling',coolant_rectifier_to_alternator='cooling',harness_b='control',harness_lower_left='control',harness_lower_right='control',harness_overspeed_valves='control',harness_overspeed_aft='control',harness_power='control')
OD=dict(harness_battery_b=8,harness_battery_overspeed=6,harness_overspeed_supply=6,harness_b=12,harness_lower_left=9,harness_lower_right=8,harness_overspeed_valves=6,harness_overspeed_aft=6,harness_power=8)
REMOVED=dict(coolant_pump_to_rectifier='now coolant_pump_to_brake',coolant_rectifier_to_converter='now coolant_converter_to_rectifier, flow order changed',coolant_converter_to_brake='now coolant_brake_to_converter, flow order changed',coolant_brake_to_alternator='now coolant_rectifier_to_alternator')
# fill line from the reservoir to the pump inlet
R['coolant_fill']=[(352,5,210)]+arc(352,183,88.4,148,3)+[(361,-175,75),(361,-188,50),(361,-194,20),(361,-228,-15),(361,-228,-60),(380,-228,-100),(410,-228,-170),(410,-186,-215)]
R['fuel_feed_main']=[(414,200,-318),(455,200,-318),(455,226,-200),(455,220,0),(500.1,220,0),(500.1,199.1,0)]
R['coolant_alternator_to_cooler']=[(225,86,-28),(225,190,-62),(225,190,-150),(222,104,-215),(222,104,-310),(245,86,-310)]
def lines(Y):
    L=[dict(q,points=R.get(q['tag'],q['points'])) for q in Y.L if q['tag'] not in REMOVED and q['tag'] not in NEW]
    for q in L:
        if q['tag']=='coolant_fill':q['od']=10
    for t,s in NEW.items():c=s=='cooling';L.append(dict(tag=t,system=s,od=(4 if 'bleed' in t else 10 if 'contactor' in t else 22) if c else OD[t],wall=(.8 if 'bleed' in t else 1. if 'contactor' in t else 1.5) if c else 0,material='6061 aluminium' if c else 'shielded cable',fireproof=not c,points=R[t]))
    return L
def comps(Y):
    return [dict(q,centre=MOVE[q['tag']][0],size=MOVE[q['tag']][1] or q['size'],mount=MOVE[q['tag']][2]) if q['tag'] in MOVE else dict(q) for q in Y.C]

# ---------- structure. Box beams: plate = [x0,x1,y0,y1,z0,z1] envelope, t = wall. Rings: x range and radii. Struts: start, end, section.
AL,TI='2219-T87 aluminium','Ti-6Al-4V'
STRUCT=[
 dict(tag='front_ring',part='Front accessory ring',shape='ring',x=[-15,-8],radius=[166.2,178],material=TI,joins='welded to the inlet shell in two halves, split at clock 90 and 270; local cut-out for the ice sensor (clock 160). Ten lugs 16 wide, 6 thick, to radius 186, on the rear face at the deck posts, longerons and tank links, each with an M5 insert. Nearest hot part is the anti-ice ring, 10 ahead',mass_kg=.44),
 dict(tag='deck_beam_left',part='Upper deck beam, left',shape='box',plate=[-24,470,130,154,162,198],t=1.6,material=AL,joins='deck sheet, posts'),
 dict(tag='deck_beam_right',part='Upper deck beam, right',shape='box',plate=[-24,470,-154,-130,162,198],t=1.6,material=AL,joins='deck sheet, posts'),
 dict(tag='deck_sheet',part='Upper deck sheet, front part, under the rectifier',shape='sheet',plate=[-20,286,-160,160,198,200],t=1.2,note='1.2 sheet with pressed beads, 2 high overall',material=AL,openings=[dict(use='power bar sleeve',x=[170,246],y=[88,109]),dict(use='coolant pipe to alternator, 26 dia',x=[49,75],y=[-125,-99]),dict(use='lightening and cooling air',x=[-5,35],y=[-90,90]),dict(use='lightening and cooling air',x=[90,160],y=[-90,75]),dict(use='lightening and cooling air',x=[262,276],y=[-120,120])],joins='riveted to both beams'),
 dict(tag='aft_base_plate',part='Upper deck base plate under the brake unit, converter, reservoir and contactor box, also heat shield over the compressor case',shape='box',plate=[280,470,-160,160,198,208],t=1.2,note='hollow ribbed plate: 1.2 skins top and bottom, ribs 1.2 at 30 spacing across the engine, solid inserts at the bolts and spacers; laps the front sheet by 6 on a step',material=AL,openings=[dict(use='coolant pipe from reservoir, 14 dia, with a solid rim',x=[345,359],y=[-2,12])],bolts='6 x M5 into each beam',joins='both deck beams, coolant_fill',mass_kg=.55),
 *[dict(tag=f'deck_post_front_{n}',part='Front deck post, thin blade that bends along x',shape='strut',start=[-6.5,sg*142,104],end=[-6.5,sg*142,162],section='24 x 3 blade',material=TI,bolts='2 x M5 at each end',joins='front ring to deck beam') for n,sg in(('left',1),('right',-1))],
 *[dict(tag=f'deck_post_mid_{n}',part='Middle deck post, fixed point of the deck',shape='strut',start=[252,sg*142,107],end=[252,sg*142,162],section='24 x 16 solid, with a 40 x 40 foot at the beam',material=TI,bolts='2 x M6 at each end',joins='mount ring to deck beam') for n,sg in(('left',1),('right',-1))],
 *[dict(tag=f'deck_post_rear_{n}',part='Rear deck post, thin blade that bends along x',shape='strut',start=[363,sg*142,111],end=[363,sg*142,162],section='24 x 3 blade',material=TI,bolts='2 x M5 at each end, foot shares two flange bolts',joins='shell flange to deck beam') for n,sg in(('left',1),('right',-1))],
 *[dict(tag=f'longeron_{n}',part=f'Side longeron, {n.replace("_"," ")}',shape='channel',plate=[-8,243.5,y0,y1,z0,z1],t=1.5,material=TI,bolts='M5 at each end; rear hole slotted along x',joins='front ring to mount ring, 3 clear of the shell') for n,y0,y1,z0,z1 in(('left_upper',161.5,170,52,66),('left_lower',142,154,-107,-93),('right_upper',-175,-166.5,34,48),('right_lower',-154,-142,-107,-93))],
 dict(tag='rail_left',part='Lower frame rail, left',shape='box',plate=[238,470,79,89,-226,-216],t=1.5,material=TI,joins='cross bars, hangers'),
 dict(tag='rail_right',part='Lower frame rail, right',shape='box',plate=[238,470,-89,-79,-226,-216],t=1.5,material=TI,joins='cross bars, hangers'),
 *[dict(tag=f'cross_{x}',part='Lower frame cross bar',shape='box',plate=[x-4,x+4,-84,84,-226,-217],t=1.5,material=TI,joins='both rails') for x in(242,292,330,422)],
 *[dict(tag=f'hanger_{x}_{n}',part='Lower frame hanger',shape='strut',start=[x,sg*84,z],end=[x,sg*84,-216],section='12 x 12 x 1.5 tube' if x!=363 else '20 x 3 blade that bends along x',material=TI,bolts='M6 at each end' if x==252 else 'M5 at each end',joins=j+' to rail') for x,z,j in((252,-158,'mount ring'),(363,-160,'shell flange'),(448,-171,'compressor case ring')) for n,sg in(('left',1),('right',-1))],
 *[dict(tag=f'tank_link_{n}',part='Oil tank front link',shape='strut',start=[-6.5,sg*70,-163],end=[12,sg*70,-212],section='10 dia tube, 1.5 wall, rod ends',material=TI,bolts='M5 at each end',joins='front ring to tank strap') for n,sg in(('left',1),('right',-1))],
 *[dict(tag=f'tank_bracket_{n}',part='Oil tank rear bracket',shape='box',plate=[212,238,min(sg*82,sg*94),max(sg*82,sg*91),-226,-212],t=2,material=TI,bolts='2 x M5',joins='tank strap to rail front end') for n,sg in(('left',1),('right',-1))],
 dict(tag='bottle_outrigger',part='Fire bottle outrigger',shape='box',plate=[226,234,-150,-91,-219,-210],t=1.5,material=TI,joins='right tank bracket to rear neck clamp of the bottle; second clamp at x 100 to the tank strap'),
 *[dict(tag=f'pump_saddle_{i}',part='Coolant pump saddle clamp',shape='clamp',around='coolant_pump',x=[x-4,x+4],web_to=[x,-89,-221],material=TI,bolts='2 x M5',joins='rail right') for i,x in enumerate((294,323))],
 *[dict(tag=f'exciter_1_post_{i}',part='Exciter 1 post with heat break',shape='strut',start=[x,-153,-114],end=[x,-183,-130],section='10 dia tube, 1.5 wall',material=TI,bolts='M5, glass fibre washers 3 thick',joins='compressor case ring to exciter 1') for i,x in enumerate((432,452))],
 dict(tag='exciter_2_bracket',part='Exciter 2 bracket',shape='sheet',plate=[385,449,154,183,171,173],t=2,material=AL,bolts='4 x M5',joins='left deck beam to exciter 2'),
 *[dict(tag=f'controller_standoff_{i}',part='Rubber mount of the controller',shape='strut',start=[x,y,z],end=[x,173,z],section='18 dia',material='silicone rubber and stainless steel',bolts='M5',joins='longeron left to controller') for i,(x,y,z) in enumerate(((55,170,59),(188,170,59),(55,154,-100),(188,154,-100)))],
 *[dict(tag=f'overspeed_foot_{i}',part='Overspeed unit bracket',shape='strut',start=[x,-172,z0],end=[x,-172,z1],section='16 x 4',material=TI,bolts='M5',joins='overspeed unit to right longerons') for i,(x,z0,z1) in enumerate(((78,10,41),(142,10,41),(78,-89,-70),(142,-89,-70)))],
 *[dict(tag=f'rear_bracket_left_{x}',part='Rear pipe bracket, left',shape='plate across x',x=[x-2,x+2],carries=[u],foot=[x,82,-184.6],t=4,material='321 stainless steel',bolts='2 x M5',joins='shroud to the pipe') for x,u in((540,'vent_core_aft'),(660,'buffer_air_aft'),(750,'oil_feed_core_aft'))],
 *[dict(tag=f'rear_bracket_right_{x}',part='Rear pipe bracket, right',shape='plate across x',x=[x-2,x+2],carries=['oil_scavenge_core_aft'],foot=[x,-88.6,-181.5],t=4,material='321 stainless steel',bolts='2 x M5',joins='shroud to scavenge pipe') for x in(750,)],
 *[dict(tag=f'overspeed_tab_{i}',part='Tab from the lower overspeed foot to the longeron',shape='box',plate=[x-8,x+8,-176,-146,-93,-89],t=2,material=TI,bolts='2 x M5',joins='longeron right lower to overspeed foot') for i,x in enumerate((78,142))],
 dict(tag='battery_plug_bracket',part='Bracket of the battery plug, feed B',shape='sheet',plate=[-5,-3,150,190,-112,-94],t=2,material=TI,bolts='2 x M4',joins='longeron left lower to plugs of harness_battery_b and harness_battery_overspeed'),
 dict(tag='case_blanket',part='Heat blanket on the compressor case, upper half',shape='blanket',x=[379,466],clock=[10,170],thickness=5,gap_mm=dict(case_ribs=4.2,deck_sheet=1.8),note='microporous silica in 0.05 stainless foil, cut out at the clamp feet, sensors, ports and case ring lugs',material='microporous blanket',joins='strapped to the compressor case',mass_kg=.25),
 *[dict(tag=f'deck_spacers_{n}',part='Deck spacers',shape='spacers',count=k,size='12 dia, 4 high' if n in('rectifier_box','converter') else '12 dia, 2 high',material='glass fibre laminate',under=u,joins=('on the two beams, y 142 left and right: ' if n=='rectifier_box' else 'brake unit to ' if n=='converter' else 'aft_base_plate to ')+n,mass_kg=.002*k) for n,k,u in(('rectifier_box',8,'z 200 to 204'),('brake_unit',4,'z 208 to 210'),('coolant_tank',4,'z 208 to 210'),('contactor_box',4,'z 208 to 210'),('converter',4,'z 260 to 264, heat break between brake unit and converter'))],
 dict(tag='fuel_riser_bracket',part='Bracket of the pilot fuel pipe',shape='sheet',at=[468,224.5,-169.4],carries=['fuel_feed_pilot'],t=2,material='321 stainless steel',bolts='2 x M5',joins='compressor case ring to the pilot fuel pipe, stiffened with a fold'),
]
KEPT=['oil pump, filter, cooler, heater, fuel pump, fuel filter, flow meter, valve block and inlet valve clamps, cross bars and fuel outriggers on the rails','separator clamps on the oil tank','bleed and anti-ice valve clamps on the compressor case','rear pipe sleeves and heat shields']
DROPPED=['all legs from boxes to the inlet shell (controller, reservoir, overspeed unit, exciters, brake unit)','rectifier legs at x 164, 172, 356 and 420','oil tank struts to the inlet shell','frame hangers at x 283 and 392','coolant pump clamp to the shell','separate rectifier coolant adapters at x 138']
