# 3D models, Design Revision 3: checks and changes (corrected after the independent review)

First-pass concept, not for manufacture. Geometry checks only: no stress, heat, vibration or flow analysis was run on the models. Someone qualified must check the design. All lengths are TG200 mm unless stated; TG400 is 1.41421356 times larger.

| Model | Source | Parts placed |
|---|---|---|
| TG200 cutaway | see `models/` | 331 |
| TG400 cutaway | see `models/` | 331 |
| TG200 complete machine | see `models/` | 392 |
| TG400 complete machine | see `models/` | 392 |

The cutaways leave out what stands in the opened sector: overspeed unit, both exciters, bleed valve, anti-ice valve, contactor box, their lines, and the rear speed probes at clock 126 and 198. The complete machines show them.

## How each review finding was handled
| No. | What was changed | Result |
|---|---|---|
| D1 | Pilot and main fuel pipes no longer cross. Main turns at x 452 and crosses the forward bulkhead at y 220, z 0; pilot turns at x 468 and crosses it at y 217.7, z -32. `pipes.py` now checks every pipe against every other pipe, also inside one system. | No crossing. No fuel pipe is closer than 5 mm to another pipe. See the list below for pairs under 5 mm. |
| D2 | Each fuel pipe has a bellows seal at the shroud (holes 14 and 12 mm for the 8 and 6 mm pipes) and a sliding seal in the forward bulkhead: a floating plate, 22 and 20 mm wide and 1.5 thick, in a guide ring with a front lip, in front of a hole of 14 and 12 mm. The rigid bulkhead fittings are gone. | 3 mm all round at both places. The next fixing is the valve block, so about 425 mm of each pipe is free up to the manifold. One shared plate, as the systems thread proposed, leaves only 1.5 mm, so two plates are drawn and the pilot pipe moved to z -32. |
| D3 | Insulated sleeves on oil feed, oil scavenge, vent and buffer air, from x 832 to the shroud fittings, and on vent and buffer inside the hot section. Vent and buffer pipes changed places in the strut: vent x 862, buffer x 878. The vent is flattened to 14 x 9 in the strut with insulation round it. Steel heat shields stand at the exhaust flange at clock 342 and 270. | Bare vent pipe to exhaust duct flange 21.1 mm, over its sleeve 19.7 mm. The other sleeves (buffer, scavenge) are 4.7 mm from the duct flange or more. |
| D4 | Forward extinguisher branch at x 400, open outlet at (400, 130, -368), with a post to the oil cooler. | Closest to coolant pipe 25 mm, scavenge pipe 15 mm. |
| D5 | Aft cage has 15 slots from clock 6, so slots centre on both probes. | 1.1 mm probe to cage (1.5 on TG400). Probe temperature in the strut stays open. |
| D6 | Three clamps at x 572, 685 and 800 hold all four rear pipes and stand on the shroud. | Not vibration checked. |
| D7 | The bleed outlet ends at a flange, marked as the aircraft duct interface. | The aircraft must duct it overboard. |
| D8 | The rear vent falls 13 mm from x 873 to the separator, about 1.1 degrees. The fuel pipe from heater to filter moved to z -287 to make room. | A larger fall does not fit above that fuel pipe. In climb or descent the fall can reverse. |
| D9 | Labels moved and footers wrapped in all pictures. | Pictures redone. |
| D10 | Sensor positions in the as-drawn files now match the drawing. | NS, NR, VF, VR, VA2, TB2, TB3 updated. |

## Check results
- Overlaps on all four models: none, except the turbine vane ends set into their nozzle rings (1 to 2 mm on TG200), drawn that way on purpose.
- Pipe against pipe, 990 pairs on each machine. Under 5 mm: oil feed and scavenge beside each other in the bottom strut and shared sleeve (0.4 by the check, which counts a full sleeve on each; they share one sleeve there), scavenge sleeve to buffer sleeve 2.4, buffer to vent sleeve in the strut 2.4, the two alternator oil feeds near their branch 3.3. Branch joints touch on purpose (bleed to anti-ice, coolant fill).
- Loose parts: every fixed part touches its support, except bearing balls and cages, the winding in its slots and the sliding fire seal plates.
- Rotor turned to five angles: no contact except the seal bores, drawn at the shaft diameter. Smallest gaps on TG200: 0.09 mm at the nozzle ring lands, 0.10 impeller to diffuser, 0.27 impeller to shroud, 0.48 blade tips. Lock nut to seal 0.4, rear speed probe tip to nut 0.9, front probe to toothed wheel 1.2.
- Fuel units to the compressor case: filter 97, pump 107, valve block 163, flow meter 192 mm on TG200; 138, 152, 230 and 272 mm on TG400. Fuel pipes: 10 mm (TG400 15 mm).
- Fuel pipes to high voltage parts at least 225 mm, to ignition leads and harness 77 mm.

## Moved from the systems data. Exact points: TG200-as-drawn.json
1. Buffer air x 878 and vent x 862 in the strut at clock 342. Outside the shroud the vent goes (862, 218.7, -71.1), (873, 146, -297), (195, 146, -310). Buffer goes (878, 204.5, -66.4), (890, 126, -272), (477, 126, -272).
2. Oil feed x 862 and scavenge x 877 in the bottom strut. The shared sleeve runs x 855.7 to 885.3, because at 888.3 it would cut the frame flange (x 886 to 890).
3. The struts at clock 342 and 270 are 39 mm long (x 850 to 889) and 17 mm thick.
4. Superseded, see the update at the end: front bearing vent leaves through the inlet strut at clock 342 (x 351).
5. Extinguisher line passes the forward bulkhead at (490, -182, -114) and enters the shroud at x 516.
6. Rear speed probes at x 872.4, clock 126 and 198. Front speed probes at x 315.5 over the toothed wheel. Rear vibration pickups at clock 54 and 324, rear bearing temperature at 40.
7. Tank vent and drain ends follow the tank faces.
8. The shroud bead at x 860 is left out; the pipe fitting needs the space.

## Not drawn
Fire tray and housing drains, fuel line sleeves, tank heater, floating carbon seals in the bearing housings, damper piston rings, the drilling that links the vent pipe to the rear bearing housing cavity (at least 80 mm2, from the systems thread), winding temperature, bus voltage and current, ambient pressure sensors, valve position switches, coolant temperature at the alternator outlet, sensor wiring beyond the main harness.

## Open points
1. The fuel pipes are free over about 425 mm and are not vibration checked. The pressurising valve hangs on the main pipe at x 460 to 482. An added clamp must leave at least 250 mm free up to the manifold. Bellows and sliding seals are made-to-order parts and are not fire tested.
2. A burst rotor hub is not contained. The blade ring is not shown to be burst containment.
3. The struts at 342 and 270 are longer and thicker than the other three. The reviewer estimates that exhaust blockage rises from about 8% to 11%. Exhaust loss, strength, heat and the excitation of the third blade row have not been checked.
4. Temperatures of the sleeved pipes are the systems thread's estimate, not analysed on this geometry. The scavenge and buffer sleeves are close to the exhaust flange.
5. The vent sleeve passes 3.5 mm from the rear mount arm. Movement in service needs a check.
6. In climb or descent the vent pipe fall can reverse. The rear speed probe temperature inside the hot strut is not known, and the probe type is not selected.
7. Brackets, clamps, pipe supports and the bleed boss are not stress or vibration checked.
8. Pressurised bottle, high voltage and hot parts need the normal guards and warnings.

## SUPERSEDED 2026-12-26, first inlet: air inlet duct and control sensors
The side ducts and plenum below were replaced the same evening, see the last section.

First pass. The independent review was done before this update, so the inlet has not been reviewed.

Drawn: two side ducts, plenum with seals, turning vanes, debris pockets and drains, inlet barrel lip moved to x 306 as a hollow 10 mm roll, five identical inlet struts (clock 54, 126, 198, 270, 342), oval front bearing vent at 342, third rear speed probe (clock 54), two P3 taps and one fast P3 sensor, two P2 probes (clock 160, 255), inlet temperature probes at 105 and 310, ice sensor, lip and bay temperature sensors, P2 and P3 tubes to the controller, front speed probe leads behind the struts. Inlet case labelled as machined from a 2618-T61 forging.

Checks: no overlaps on any of the four models apart from the vane ends in their nozzle rings; every fixed part touches its support, with the same exceptions as above; pipe against pipe, 1,176 pairs per machine, no new clashes; rotor clearances unchanged.

Moved from the systems data (TG200): ignition lead 1 to x 230 (front mount pin); rear pickup at clock 54 to x 857; ice sensor to x 78 (stiffening bead); front bearing temperature sensor to clock 54; anti-ice pipe into the lip at clock 175; accessory struts from x 302 and 312 to x 420 and 349 (they stood in the plenum).

Open:
1. The plenum rear hole (radius 165) cannot pass the rolled lip (radius 169.8), so the plenum must be split in two halves at y 0. It is drawn as one part; the joint is not designed.
2. The oil manifold block crosses the plenum rear wall. Wall and seal are notched and need their own seal.
3. The accessory rails overhang more at the front. Support, struts, ducts and plenum are not stress or vibration checked.
4. The air path from the lip into the double duct walls, and the lip slots, are not drawn.
5. The labelled pictures in pictures-r3/ were made before this update and do not show the inlet.

## CURRENT inlet, 2026-12-26 evening: straight ring-shaped duct
Drawn from `inlet_duct_TG200_mm` in the systems files after review points E1 to E9. The reviewer closed the duct data for this design stage; the reviewer checked these 3D models and closed E9, F1 and F2 on 2026-12-26, with no open findings on the drawings. For the next save: on TG400 move the nut plates forward with the screws (about 2 mm of plate is left in front of the holes).

Drawn: titanium shell (r 165, 1.2 thick, x -40 to 366) outside the inlet case barrel, bolted through its flange to the compressor case; titanium front mount ring; heated nose; liner and hub fairing; contraction ring; five service plates in a front and a rear part with bolting flanges; five struts x 311 to 355, 18 thick; hub ring, damper housing nose, centrebody and shroud lip recut to the new wall curves; alternator oil and coolant ports at x 52, 62, 66; power bars in the plate at clock 54; anti-ice ring; moved boxes, brackets and pipes; rear lock nut 8 wide, three probes at x 874.2, closed rear cover at x 886.

Checks on all four models: no overlaps apart from the vane ends set in their nozzle rings; every fixed part touches its support (exceptions: bearing balls and cages, winding, sliding fire seal plates); 1,176 pipe pairs per machine, no new clashes; rotor gaps unchanged.

Moved or added against the data (TG200 mm):
1. Structural cone and hub ring, after review points E9 and F1: hub ring from x 310.5, cone land x 307.5 to 328 with notches from x 310 for the five struts, struts at full length down to the hub. 15 screws, M5 on TG200 at x 319.5, M8 on TG400 (true size) at x 317.2 in TG200 scale (2.3 further forward than the data, so that the heads stay under the fairing), washers, spot-faced seats at radius 59.9, steel nut plates from radius 47.6, scalloped at the front speed probes.
2. Cone land starts at x 307.5 instead of 311, so that the spot faces do not cut the wall through. Radial room from screw head to fairing: 0.1 to 0.7 mm. Tight, needs a tolerance check.
3. Front vibration sensors from x 327 (no room under the fairing) to the cone at x 296, clock 60 and 120.
4. Front speed probes end at radius 65. Their leads run forward under the fairing at x 292 and 300 and leave through the plates at 342 (two leads) and 198 (one).
5. Front bearing temperature sensor to clock 198, x 330.
6. The shell has openings for the oil manifold block, the vent boss and the P2, T1 and temperature sensors of the inlet case.
7. Damper housing meets the hub ring at x 348.4. Its nose ends at x 367, radius 31.8 or less. Centrebody runs from x 367 to 392.6.
8. Pipe spacing after review point F2 follows the data: at least 10 mm at the hot anti-ice pipe, 5 mm between the other pipes named there.
9. Main harness leaves the controller straight for 14 mm.

Not drawn: joints and joint bolts of the two shell halves, mount ring, liner and fairing; screws of the front plates; keys at the plate feet; liner drains and vent; slanted drillings in the bottom strut; anti-ice passages in the plates; seals of the shell openings.

Open: shell with its slots, mount ring, struts and plates are not stress or vibration checked on this geometry. The videos show the F2 pipe positions from before the last change (up to 7 mm different) in the outside views. In the assembly video the pipes are shown after the service plates; in the written order they are fitted before them.
