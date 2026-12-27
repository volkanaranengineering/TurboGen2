# Independent review of Design Revision 3: findings

Severity: **Critical** = the system would not work safely as drawn. **Major** = correct before the results are presented. **Minor** = correct or record.
Numbers were recalculated with separate hand formulas unless marked "their solver".

## Systems (fuel, oil, control)

**S1 Critical. The oil system has no vent or breather.** oil.py lets 2 x 1.3 g/s of seal air into the aft bearing housing. At 390 K that is about 80 L/min per 1.3 g/s at sea level and about 175 L/min at 20,000 ft. The aft suction element moves 7.2 L/min, of which 1.6 to 1.8 is oil. The rest has no exit, so housing pressure rises to seal pressure and oil leaves through the seals, at the front bearing into the compressor inlet. The four suction elements also send about 12 L/min of air to a tank with no vent. CS-E 570 requires the oil system and tank to be adequately vented. Needed: vent lines from the housings and tank, an air/oil separator, overboard outlet, housing pressure at 20,000 ft, mass, and the oil use that follows (0.05 L/h is assumed).

**S2 Major. The overspeed unit's valves are contradictory.** Component text and write-up say it closes both shut-off valves. The actuator list gives it valve 2 only. If only valve 2 is right, one stuck valve removes the independent protection. State one design, add a test of each valve at every start or stop.

**S3 Major. The speed probes cannot see every overspeed case.** All probes sit at x 297 on the flexible coupling (x 276 to 318) and share one toothed wheel. (a) The data does not say which half carries the wheel. On the alternator half, a broken coupling shows falling speed while the core runs away. (b) If the core shaft parts between impeller and turbine, the front slows while the turbine alone (J about 0.037 kg m2, 446 kW) goes from 100% to 120% in about 0.45 s if gas power held. (c) No action is defined for lost speed signals. Needed: wheel on the core side, fuel cut on lost signal or impossible deceleration, and see R1.

**S4 Major. One 28 V fault can stop the engine, possibly both.** One converter and one 28 V bus feed pumps, valves and both controller channels. The aircraft battery backup is an open point, with no requirement given. If both engines share it, one short circuit could stop both. CS-E 50(h) asks that loss or dips of aircraft power cause no hazardous effect. Needed: separate, isolated supplies per engine, two protected feeds, a dip ride-through time, and battery energy for restart plus oil run-on.

**S5 Major. Fuel parts are mounted on the hot compressor case.** Filter, pump and valve block sit 10 mm from it. Compressor exit air is 199 C at sea level ISA and 230 C at ISA+20 (T3 472 and 504 K, checked by hand). Jet A self-ignites at about 238 C, so margin is 8 C against the usual 28 C. Solenoids and the pump motor also will not take it, and still fuel will bake after shutdown. Move them to a cooler mount or add insulation, standoff and temperature limits.

**S6 Major. The forward zone has fuel, oil and ignition sources but no fire protection.** Both fire loops are aft of x 490. Fuel filter, pump, meter, valves, all oil units, igniter exciters, contactors and high-voltage parts are ahead of it. Extinguishant nozzles exist in Revision 2, but no bottle is in the parts or mass. The shut-off valves are downstream of heater, filter, pump and meter, so a leak there can only be stopped by an aircraft valve that is not specified. Needed: detection forward, drains, ventilation, an upstream fireproof shut-off, and a bottle or a stated aircraft responsibility.

**S7 Major. The coolant freezes inside the envelope.** 50/50 glycol freezes near -37 C. The cold ceiling used for the fuel heater is -44.6 C. Use about 60% glycol and redo pump and radiator, or set a limit and a bypass.

**S8 Minor.** Pump pressure leaves out the 1.5 bar pressurising valve: 13.5 bar, not 12.0, and about 154 W, not 137.
**S9 Minor.** Fuel inlet pressure is not specified. At 20,000 ft ambient is 0.47 bar and the filter warning alone is 0.35 bar. State the minimum inlet pressure and the fuel grade.
**S10 Minor.** Lowest flight flow, 26 kg/h, comes from points their solver marks not valid (outside the turbine map). It also equals the pilot-only limit of 26.0, so staging would switch back and forth. Add hysteresis and allow for filling the 35 mL main ring.
**S11 Minor.** Start energy leaves out pumps, controller and exciters: 1.4 kW for 29 s adds about 42 kJ to 217 (the term is multiplied by zero in protect.py).
**S12 Minor.** Front bearing seal air is given 0.10 kW, the same flow at the aft bearing 0.30 kW.
**S13 Minor.** The oil tank heater has no power figure or load. -45 to -30 C needs at least 106 kJ, about 180 W for 10 minutes.
**S14 Minor.** Magnet voltage at 120% speed is 432 V on TG200 and 863 V on TG400, above the bus and the 800 V contactors. State the limits for contactors, capacitors and converter in overspeed.
**S15 Minor.** Mass leaves out vent and separator, extinguisher bottle, tank heater and drains.

## Rotor, turbine and cycle

**R1 Major. No answer to a core shaft failure.** Impeller, tunnel shaft and drum are joined by face teeth and one stretch bolt each end, plus a flange. If it parts, the turbine alone reaches 120% in about 0.45 s at held gas power, and front probes do not see it. Declare shaft, bolts and flange critical parts with stress and life evidence, or give an aft speed pickup or another turbine limit. See S3.

**R2 Major. Surge margin is thin where the write-ups claim full power.** From their map (Rline 1.0 taken as surge), constant-speed margin at sea level ISA-20 is 8.6% new and 4.3% with a turbine six points worse; at ISA 9.4% and 5.2%. The diffuser vanes, not in the map, can reduce it further. "Makes rated power at all points" needs this limit beside it. Holding 8% bleed open does work in the cycle: 108.6 against 100.2 kg/h at sea level ISA.

**R3 Minor.** The core's bending critical speed is 1.22 times rated (their model). Overspeed peaks near 1.10, so the gap is 11%, about the model's own error. State it and confirm bearing support stiffness.

## Checked and agreed

Cycle temperatures and powers (hand check of T3 and turbine power within 1%); bearing heat read from NASA TP-1808 figure 7 and its TG400 scaling; radiator heat and airflow for 22 kW; oil/fuel heater; overspeed peaks of 108.5 and 109.6%; bleed valve 8 to 10% flow; average disc stress 308 MPa at rated speed (theirs 305 to 309); 62 sensors; mass totals.

## Status after corrections

- **R1 closed for this design stage.** My own model, with the compressor slowing as the turbine speeds up, detects a 3% difference in 22 ms and peaks at 110.4%; the 107% trip alone gives 115.4%. Still open by nature: material, crack-growth life, spin and burst evidence for the critical parts.
- **R2 closed for this design stage.** Recalculated with systems loads on 55 points: lowest margin 18.6% new, 13.4% with a turbine six points worse (TG400 18.7 and 13.6%). Still open by nature: effect of the diffuser vanes, compressor CFD and rig test.
- **R3 closed for this design stage.** Critical speeds 0.30, 0.68 and 1.32 times rated on rerun; 20% above a 110% peak. Their beam model, not an independent one.
- **Side effect for S5:** compressor exit at sea level ISA+20 is now 511 K (238 C), equal to the Jet A self-ignition temperature.
- **S1, S5 to S15 closed for this design stage** (checked 26 Dec, second issue of the systems files, which reproduce from their scripts). Vent flow 121 L/min per housing and 1.1 kPa at 20,000 ft agree with my calculation; 0.42 g/s through a 0.035 mm carbon ring is plausible (I get about 0.5). Pump pressure 13.0 bar accepted. Still open by nature: seal leakage and oil loss tests, soak-back temperature, bay ventilation, extinguisher quantity, pilot and main spray quality at the 26 kg/h floor (main nozzles see only about 0.1 bar there).
- **S2 reopened, Major.** Valve logic: a spring-closed solenoid valve with two coils stays open while either coil is energised, if each coil can hold it alone. Then neither unit can close it by itself. The write-up says either can.
- **S3 open in one detail, Minor.** "Cut on loss of two signals" would also act at standstill and early cranking, when magnetic pickups give no signal.
- **S4 open in one detail, Minor.** The 50 ms ride-through covers 10 mF for the controller, but the valves close in about 25 ms without power, so the engine would stop.
- **S2, S3, S4 closed on the third issue of the systems files.** Each valve has one coil behind two switches in series, so either unit closes both valves and a failed switch is found by the test before ignition. The new trips arm only when the valves may open, above 10% speed; I calculate 2.2 s (TG200) and 3.1 s (TG400) to reach it. Losing both 28 V feeds is now stated as an engine shutdown. The formal failure analysis is still open by nature.
- **3D models:** findings D1 to D10 below. All ten are closed for this design stage, see "Status of the 3D findings".

## 3D model findings (first issue, TG200 mm)

I compared the as-drawn data of both machines with the systems data by script, and looked at pictures 01 to 08, 12, 14 and 18.

| No. | Severity | Finding | Evidence | What is needed |
|---|---|---|---|---|
| D1 | Major | The pilot fuel pipe passes through the main fuel pipe beside the valve block. | Both are at (452, 200 to 204, -318) in TG200-as-drawn.json, with centre lines 4 mm apart where at least 7 mm is needed just to touch. It is visible in picture 04, and TG400 has the same points. The overlap check missed it, probably because pipes of one system are one part. | Reroute one pipe with at least 5 mm clearance. Repeat the overlap check pipe against pipe inside each system. |
| D2 | Major | The main fuel pipe enters the fire shroud through an open hole with 0.6 mm gap. | The case at the fuel ring (radius 215 mm) grows about 1.6 mm for an estimated 450 K rise, so the pipe would touch. The open hole is also a fire path. | Sealed fireproof fitting that allows at least 3 mm movement, for both fuel pipes. |
| D3 | Major | Rear oil, vent and buffer air pipes are bare aft of x 832, and the vent pipe is 4 mm from the exhaust duct flange. | Points in TG200-as-drawn.json and results-r3.md. The vent carries oil mist, and the flange is next to the exhaust gas. | Fireproof sleeves up to the shroud fittings, a heat shield, and at least 15 mm to the flange. |
| D4 | Major | The only extinguisher outlet is in the hot section. | The pipe ends at x 516, inside the shroud. The fuel units and oil pump are in front of the bulkhead, and the systems write-up gives the one bottle to both zones. | A second outlet in the forward zone. |
| D5 | Major | The rear speed probe has 0.25 mm to the bearing cage. | The cage moves up to 0.15 mm, before heat growth and tolerances. This probe detects shaft failure. The sensor family quoted stops at 205 to 230 C. | At least 1 mm in the slot, and an open item for probe temperature inside the strut. |
| D6 | Minor | Long rear pipes have no supports. | My estimate for the empty 12 mm vent pipe over 685 mm: 66 Hz with pinned ends, 149 Hz with fixed ends. Full rotor speed is 750 Hz, so every start passes through this. | Clamps, about three on each long pipe. |
| D7 | Minor | The bleed valve blows hot air into the engine bay. | Outlet at (392, -290, 0), 77 mm from the anti-ice valve. Compressor exit air reaches 238 C, and the limit around the fuel parts is 85 C. | Duct it overboard, or state it as an interface with the aircraft. |
| D8 | Minor | The long rear vent run is level at z -310, so condensed oil can collect. | Points in TG200-as-drawn.json. | A steady fall toward the separator. |
| D9 | Minor | Some picture labels are wrong. | Pictures 01 and 14: label 1 "Magnet rotor" points at the coolant pipe. Picture 04: label 12 "Fire extinguisher bottle" points at the detection loop, and label 14 "Forward fire loop" at a fuel pipe. The footer is cut off in 04, 05, 06 and 07. | Move the labels and wrap the footer. |
| D10 | Minor | The as-drawn data keeps old sensor positions. | NS still x 297 (drawn 315.5). NR still x 875 at 20 and 200 degrees (drawn 872.4 at 126 and 198). VR still 0 and 90 degrees (drawn 54 and 324). | Update the sensor list. |

Checked and agreed: all 26 units are present on both machines, with positions and sizes within 1 mm of the systems data. All pipes in the systems data are present. Apart from D1 and intended joints, my centre-line check found no pipe through another pipe or a unit. The closest fuel pipe is 21 mm from the compressor case. The upstream shut-off valve, separator, vents, forward fire loops, front toothed wheel on the core side and rear probes are drawn.

Listed as not drawn and left for detail design: fire tray, housing drains, fuel pipe sleeves, carbon seals, damper rings, strut heat shields and others in results-r3.md.

### Status of the 3D findings
Checked on the corrected as-drawn files of both machines and on pictures 01, 04, 05, 07 and 14.

- **D1, D4, D6, D7, D9, D10 closed.** My centre-line check of all pipe pairs finds only intended branch joints. The forward extinguisher outlet, clamps, bleed flange, labels and sensor positions are corrected.
- **D3 closed.** Sleeves reach the shroud fittings and the vent sleeve is 19.7 mm from the exhaust duct flange. The scavenge and buffer sleeves are 4.7 mm or more from it, behind a heat shield. Pipe temperatures are an estimate and need analysis.
- **D5 closed.** 1.1 mm from probe to cage, with a 15-slot cage. The probe temperature in the strut stays open.
- **D8 closed.** The vent falls 13 mm. In climb or descent the fall can reverse, which stays open.
- **D2 closed on the second correction.** Both fuel pipes now pass the bulkhead through sliding plate seals and the shroud through bellows, with 3 mm all round. About 425 mm of each pipe is free up to the valve block, which gives about 40 MPa bending stress for 1.6 mm movement. Vibration stays open: I estimate a first mode between about 200 and 460 Hz for a 300 mm span of the main pipe, which the rotor passes at each start, and the pressurising valve adds mass to it.
- **New open point:** two exhaust struts are now 39 mm long and 17 mm thick. I estimate exhaust blockage rises from about 8% to 11%. Loss, strength and excitation of the third blade row are not analysed.

## Final status, 2026-12-26
All 28 findings (S1 to S15, R1 to R3, D1 to D10) are closed for this concept stage. Closed means corrected in the data and models and checked by calculation or geometry. It does not mean proven by test or approved by a qualified engineer.

Open for the next stage, most important first:
1. A qualified engineer must check the design. The rotor hubs are critical parts, and a hub burst is not contained. Their life and burst evidence is missing.
2. Compressor surge margin with the new diffuser vanes needs flow analysis and a rig test.
3. Critical speeds, blade modes and the effect of the larger exhaust struts need better models.
4. Fire protection needs its extinguisher quantity, bay ventilation, fire tray, drains and seal fire tests.
5. Temperatures need analysis: rear vent and oil pipes (coking), rear speed probe, fuel parts after shutdown.
6. Pipe vibration, clamps and brackets are not analysed.
7. Oil system: seal leakage, oil loss, vent drainage in climb and descent, and negative g.
8. Fuel spray quality at the lowest flow, alternator short circuit and the formal failure analysis.
9. Power need, SAIL and engine size are for the user to give. Two TG400 are about 832 kg with coolant, oil and radiators, or 55% of the 1,500 kg take-off mass. Two TG200 are about 363 kg, or 24%.

## Added sensors and control logic (review of 2026-12-26, after the first review closed)
The present inlet duct is being redesigned, so it is not reviewed here.

| No. | Severity | Finding | Evidence | What is needed |
|---|---|---|---|---|
| C1 | Major | The two P2 probes have no heating, so ice can block both at once. | No heat is given in the data for the probes at x 322. A blocked tube with a weep hole reads near static pressure. The rule "P2 more than 2% below ambient" would then cut power to 75% on both engines in the same icing cloud, and the corrected speed would be wrong. | Heated probe heads (or warm air), plus a check of P2 against speed, P3 and T1. A P2 fault alone must not reduce power. |
| C2 | Major | One fast P3 sensor can shut the engine down. | P3F has a count of 1 and feeds both channels. Three false events in 10 s stop the engine, which also breaks the rule that each channel has its own sensors. | Act only when a steady P3 sensor confirms the drop. Their tubes respond in well under 10 ms (lag 0.07 ms, first resonance 124 Hz). Otherwise fit a second fast sensor. |
| C3 | Major | One rotor angle sensor can cause a fuel cut. | RP has a count of 1, and a 3% difference to core speed takes the load off and cuts fuel. | Confirm with the electrical frequency the rectifier already measures in the phase currents. Without agreement: fault message only. |
| C4 | Major | The rear speed target is too narrow for axial movement. | The rear nut is 4 mm wide (x 870.2 to 874.2) and the probe tip 3.6 mm (x 870.6 to 874.2). The rotor is located at the front bearing, 511 mm away, and slides at the rear. I estimate 1 to 2 mm movement against the case when heating and cooling. All three probes lose signal together, and losing two cuts the fuel. | A slotted target about 8 mm wide, centred for the hot running position, in steel that stays magnetic at temperature. State the movement range. |
| C5 | Minor | The surge action does not say what the electrical load does. | My rotor model, with fuel at the lower limit for 0.5 s: speed falls to 92% if the load stays on. If the load is taken off and stays off when fuel returns, speed passes the 107% trip. | State the load during the 0.5 s and when it returns, tied to speed. |
| C6 | Minor | The blocked-inlet check is too fine for two absolute sensors at altitude. | Clean 0.9%, blocked 2.2%, limit 2%. Assuming 0.25% of a 1.2 bar range for each sensor, two sensors can differ by 0.6 kPa, or 1.3% of ambient at 20,000 ft. | A differential P0 to P2 sensor, or zeroing both at standstill before each start. Update the limits for the new duct. |
| C7 | Minor | The fuel to P3 limit needs correction for conditions. | The steady ratio in the data runs from 17.2 to 29.5 kg/h per bar, so one curve 15% above a single value is wrong at most points. | Schedule it on corrected speed and inlet temperature. |
| C8 | Minor | An ice detector fault that is not noticed leaves the anti-ice off. | There is one detector, in the left duct only. The +5 C rule acts only when the fault is known. | Use the +5 C rule as the normal setting in flight, or add a second detector. |

Checked and agreed: 77 sensors in total. The third rear probe and 2 out of 3 vote remove the risk of a false cut from one failed probe. Two separate P3 taps are right. The 0.4 mm bleed hole in the P3 tube costs 0.08 to 0.14% of pressure by my estimate (theirs 0.1%). Speed signals are 4.5 kHz at full speed. The rear coil temperature, 190 to 240 C, is stated as a made-to-order item.

Status: C1 to C8 are corrected in the data and closed for this design stage. C4 (8 mm wide target, closed rear cover) still has to be checked in the 3D models.

### Rotor answers checked (2026-12-26)
- **C4, axial movement:** I accept the rotor thread's 1.5 mm either way as design value (its estimate is -1.2 to +1.0 mm, mine was 1 to 2 mm). The present nut has only 0.4 mm to the aft labyrinth, so it could touch it. An 8 mm nut and a closed rear cover at least 3.5 mm behind the stub are the right change. Not yet drawn.
- **Impeller blade vibration limits:** agreed for this stage. 3, 4 and 6 per turn at most 1% of the mean axial velocity (target 0.5%), and 2, 5 and 7 at most 3%. I reran the script: 23 MPa alternating per 1% at 6 per turn and about 96 MPa per 1% if 4 per turn meets the first mode in the start. The load formula is standard thin-aerofoil theory. The 0.2% damping is on the safe side, because the same script gives 0.9 to 1.3% from the air alone. The blade surface is assumed, so the real modes need the final shape.
- **Inlet struts, corrected:** the first check used a 45 mm span by mistake, and my review did not catch it. The real span is 103 mm. Stiffness is 360 MN/m (mine about 355), stress 162 MPa on TG200 and 184 MPa on TG400. The margins on 240 MPa yield are 1.5 and 1.3, before stress around the drillings and heat stress. Critical speeds with the struts are 0.289, 0.647 and 1.293 of rated speed, still clear.

## New ring-shaped inlet duct (review of 2026-12-26)
The concept is right: straight flow, 3.7 to 1 contraction, and lower loss than the first duct.

| No. | Severity | Finding | Evidence | What is needed |
|---|---|---|---|---|
| E1 | Major | The outer wall meets the impeller at a sharp angle. | The wall slopes inward at 53 to 54 degrees up to x 394, then the impeller shroud runs straight aft. My flow calculation (axisymmetric, no friction) gives a wall speed of about 4 times the mean at that corner, then a drop to the mean. Real air would separate at the blade tips. The hub has similar kinks at x 369 and 394. The stated loss of 0.34% stops at x 372 and does not see this. The dynamic pressure at the eye is about 13% of ambient, so a loss factor of only 0.05 there costs about 0.65%, twice the rest of the duct. | Outer wall that ends axial at the eye with no kinks. A blend from x 320 to 394 halves the peak to 1.9 in my calculation. Round the hub corners, and count the loss to x 394. |
| E2 | Major | The front mounts now hang on an aluminium shell in the fire zone. | 6061-T6 ring and shell, beside the fuel units and oil tank. EASA CS-E 130(g) asks for engine mounting structure to be fireproof. EASA guidance for rotorcraft (CM-S-015) accepts aluminium only with a fire test, or analysis supported by a test. | Steel or titanium load path from the mounts to the inlet case, or fireproof protection shown by test. State it in the design. |
| E3 | Major | The front oil feed runs through the heated nose of the bottom plate. | Oil feed 8 mm at x 28, spanning x 24 to 32. The plate nose is x 20 to 40, only about 14 mm thick at x 28, and carries bleed air of about 165 to 240 C to the nose dome. There is no room for both, and hot air touches the oil pipe. | Move the feed aft of the heated part, or leave the bottom plate without bleed air. Check the coolant pipe at x 40 in the 126 plate the same way. |
| E4 | Minor | The mount ring has little margin if the plates do not brace it. | The 99 MPa uses an assumed moment factor of 0.09. For a free ring I get 0.145: 159 MPa on TG200 and about 225 MPa on TG400 at 6 g. With the usual 1.5 factor TG400 reaches about 340 MPa, above the strength of 6061-T6 (about 310 MPa). | Size the ring without help from the plates. Together with E2. |
| E5 | Minor | Oil or coolant leaking under the liner would reach the engine air. | All alternator oil and coolant joints sit under the liner or inside the plates. The only drains are at the shell. | A sealed liner with its own drain and vent overboard, and no pipe joints inside the plates. |
| E6 | Minor | Anti-ice switches on too late. | The limit is +5 C inlet air. Air cools about 10 to 14 C as it speeds up to the eye. FAA AC 121.321-1 defines airframe icing as visible moisture with static air at or below 5 C or total air temperature at or below 10 C. | Use +10 C total temperature. |
| E7 | Minor | Aluminium parts carry the hot bleed air. | Air reaches about 190 C at +5 C ambient, and up to 238 C if the valve sticks open on a hot day. 6061-T6 loses strength permanently at these temperatures. | Stainless or titanium for the lip ring, plate noses and nose dome. |

Checked and agreed: flow areas, air speed of 38 m/s, friction and plate loss to x 372, and the size of the plate wakes (0.23% at 5 per turn, far below the 3% limit even if three times larger). Power bars of 16 x 4 mm carry about 6 A/mm2 and lose about 35 W in the plate by my estimate, which the air removes easily. Shell bending and buckling have large margins. No unit cuts the shell in the data.

Open for the next stage: flow calculation with the aircraft intake, stones, birds and hail (there is no stone pocket), ice shed from the nose, water that refreezes behind the heated parts, arc protection of the power bars, and vibration of the shell with its boxes.

Status: E1 to E8 are corrected in the data and closed for this design stage. E9 is corrected in the data but was reopened by the 3D check below.

### Added after the first issue
- **E1, new contour checked:** the outer wall in eye.py is good, with a speed peak of 1.5 times the mean. The hub starts with a radius of only 0.7 mm. I proposed another hub curve with 9 mm radius, smallest passage 1.05 of the eye area.
- **E8, Major, new:** the stiffness of the five plates between alternator and shell is not set. In the rotor thread's model, 200 to 400 MN/m puts a vibration mode at 44,000 to 47,000 rpm. Needed: plates that slide at the liner, total below 100 MN/m, stated in the data.

### Status of the inlet findings (second issue)
- **E1 closed.** Both walls end axial at the eye. Loss to the eye is 0.63% at the worst point, range 0.38 to 1.11%. The cycle allows 1.0% in all, so about 0.4% is left for the aircraft intake and nothing at the high end. This stays open.
- **E2 closed.** Titanium from the front mounts to the compressor case. Fire resistance under load must still be shown.
- **E3 closed.** First oil pipe at x 52, behind a wall at x 40.
- **E4 closed.** Free ring in titanium: 211 and 298 MPa at 6 g, 317 and 448 MPa with a factor of 1.5.
- **E5, E6, E7, E8 closed.** Sealed and drained liner, +10 C total temperature, titanium or stainless hot parts, plates sliding at the liner below 100 MN/m (141 on TG400).
- **E9, Major, closed:** the new inlet struts are weaker than stated. They are 18 mm thick only at the front and taper to a thin tail (x 318 to 355), but the 97 and 112 MPa use the formulas for a full section. With the real section I get about 180 MPa on TG200 and 206 MPa on TG400, a margin of 1.3 and 1.2 on 240 MPa. Starting the aluminium strut at x 311 instead of 320 brings it to about 106 and 120 MPa. Corrected: the strut now runs from x 311 to 355. The systems thread gets 90 and 106 MPa with its own section check, and the higher values, 106 and 120 MPa, are used. Heat stress and stress around the drillings stay open.

## 3D check of the new inlet (2026-12-26, 21:50 UTC)
I checked the as-drawn files of both machines and the four-view pictures (TG200 complete and cutaway, TG400 cutaway). I did not turn the live models myself. Boxes, pipes and sensors match the design data. No pipe or box cuts the shell or the mount ring. Rear lock nut, speed probes and closed rear cover are drawn as C4 asks: probe tips 0.9 mm from an 8 mm nut, against +-1.5 mm rotor movement. **C4 closed in the drawing.**

| No. | Severity | Finding | Evidence | Needed |
|---|---|---|---|---|
| E9 | Major, reopened | The strut is drawn from x 311, but its front is cut away below radius 66 to 71 to clear the structural cone. At the hub it still starts at x 320.5. | Reported by the systems thread, which gets 161 MPa on TG200 and 193 MPa on TG400; confirmed in the drawing script. | Hub ring forward to x 310.5, longer notches in the cone, full strut down to the hub. |
| F1 | Major | The 15 hub screws that hold the alternator cone are too small. | About M3 in the drawing. At 6 g plus short-circuit torque: about 1,000 N per screw on TG200 and 2,580 N on TG400, or about 200 and 510 MPa shear in an M3. If the joint slips, the alternator vibration near full speed rises from 0.7 to 7.7 mm/s when the plates give no support. | 15 x M5 (TG200) and M8 (TG400), high strength, steel nut plates, edge distance at least 1.5 diameters. |
| F2 | Minor | Some pipes are too close (TG200). | Anti-ice feed to coolant pipe 2.0 mm, coolant pipe to ignition lead 2.9 mm, exciter to coolant pipe 1.0 mm, contactor box to P2 tube 1.4 mm. | 10 mm at the hot pipe, 5 mm elsewhere. |

Accepted: the notched cone (about 14 and 20 MPa, hand calculation) and the 0.5 mm gap between centrebody and impeller nose, which is tight and must be confirmed by the thermal analysis.

Status in the design data (21:55 UTC):
- **F1 corrected in the data.** 15 x M5 and 15 x M8. With the chosen uneven spacing I get about 1,030 and 2,690 N on the worst screw, so the margin against slip is about 1.1. Preload scatter can use that up, so all 15 are now close-fitting shank screws in reamed holes. If the joint slips they carry the load at about 53 MPa shear and 70 to 80 MPa bearing, which I checked.
- **F2 corrected in the data.** My own route check on both sizes finds no close places left apart from intended joints.

Status in the redrawn models (22:10 UTC), from the drawing scripts, as-drawn files and new pictures:
- **E9 closed.** Hub ring from x 310.5, cone notches from x 310, struts full length down to the hub, so the 106 and 120 MPa apply.
- **F1 closed.** 15 x M5 and 15 x M8 with flat seats, washers and steel nut plates. Moving the TG400 screws 2.3 mm forward (TG200 scale) is acceptable. Tight spots for detail design: 0.1 to 0.7 mm from screw heads to the fairing, and only about 2 mm of nut plate in front of the TG400 screw holes, so move that plate forward with the screws.
- **F2 closed.** The four named places are clear. Small gaps left for the pipe vibration work (TG200): contactor box to P2 tube a 2.9 mm, the two alternator oil feeds 3.3 mm where they leave their branch, rear scavenge to buffer air 4.4 mm.

The videos show the F2 pipes up to 7 mm from their final position. This is not visible at normal size.

## Final status of the second review round, 2026-12-26
All 19 findings on the added sensors and the inlet (C1 to C8, E1 to E9, F1, F2) are closed for this concept stage, with the same meaning of closed as above. With the first round that makes 47.

Open for the next stage, added to the list in "Final status":
1. Inlet loss: 0.63% at the worst point (0.38 to 1.11%) from hand formulas and a frictionless flow model. About 0.4% is left for the aircraft intake, and nothing at the high end. A flow analysis with the aircraft intake is needed.
2. Stones, birds, hail, ice shed from the nose and water that refreezes. The inlet has no stone pocket.
3. Stress, heat and vibration analysis of the struts with their drillings, notched cone and its screws, shell, mount ring and plates.
4. Fire resistance of the titanium mount path under load.
5. Arc protection of the power bars in the inlet plate.
6. Rear speed probe: made to order, and its signal at 10% speed must be shown by test.
7. Surge detection and P2 limits must be proven on the rig.
8. Not drawn: shell and liner joints, plate screws and keys, liner drains, strut drillings, anti-ice passages.

## New outside layout, Design Revision 4 (TG200, review of 2026-12-27)
Checked from the data and scripts, first version of 07:37 UTC. The 3D models are not checked yet.

| No. | Severity | Finding | Evidence | Needed |
|---|---|---|---|---|
| G1 | Major | Pipe clamps do not meet their own vibration rule. | A line in clamps.py is commented out by mistake, so the span table is empty. With it restored, 31 of 77 spans have a first mode between 360 and 825 Hz, the range to avoid. Four are longer than the rule allows. | Move or add clamps, and publish the span table. |
| G2 | Major | Two pressure tubes trap water. | p3_tube_b dips to z 118 and climbs to 188. p2_tube_b dips to z -180, below its tap at -154. The data says all tubes rise without a dip. Ice there falsifies one controller channel. | One high point per tube, or a drained low point. |
| G3 | Major | Electronics and coolant parts now sit over the hot compressor case. | Exciters, brake unit, contactor box and reservoir are 16 to 21 mm from it, the 7075 aluminium deck sheet about 8 mm. Air inside reaches 238 C. My estimate for the sheet is 110 to 130 C; the electronics limit is about 85 C and the exciter limit about 120 C. | Temperature estimate including after shutdown, heat blanket, heat-resistant alloy for the aft deck. |
| G4 | Minor | Brake resistor and 28 V converter share a cold plate. | 200 kJ in 2.8 kg is about 140 K if not cooled. | Heat break, or proof that the converter stays cool enough. |
| G5 | Minor | Side longerons almost touch the inlet shell. | 0.2 to 0.4 mm. | About 3 mm. |
| G6 | Minor | Front accessory ring is too close to the hot anti-ice ring, and its joints are not designed. | 1.1 mm gap, no lugs for the M5 bolts. | More room, lugs. |
| G7 | Minor | Coolant air bleed, battery feed and overspeed unit supply have no route. | Not in the line list. | Add them, with the two 28 V feeds apart. |
| G8 | Minor | p3_tube_a is 3.1 mm from harness_b. | Route check. | 5 mm. |

Accepted: coolant order in steady running, the falling fill pipe, beam and post stress (21 and 52 MPa; fore and aft load roughly doubles the beam figure, still low), separation of controller, overspeed unit and looms, and the two new bulkhead openings if they are sealed.

Status after the first corrections (2026-12-27, about 07:55 UTC):
- **G1, G2, G4, G5, G6, G8 closed in the data.** My own frequency check finds no pipe span outside the rule, for straight pinned spans and 60% slowest speed. p2_tube_b still dips 11 mm at the probe and is accepted with a weep hole there.
- **G3 partly closed.** Blanket, 2219-T87 deck (114 C running, 129 C after shutdown) and exciters (86 and 106 C) are accepted as estimates. Open: the uncooled contactor box. I estimate 107 to 137 C inside at 70 C bay air with an assumed 20 to 40 W loss, against a limit of about 85 C.
- **G7 raised to Major, open.** The battery feed reaches only the controller, not the overspeed unit. A failed converter would then stop the engine, against the design's own rule.
- **Second corrections (07:50 UTC): G3 and G7 closed in the data.** The contactor box has its own cold plate. At 500 A (200 kW at 400 V) and an assumed 0.62 milliohm the loss is 155 W, four times my first figure; the estimate is 80 C inside the box and 93 C at the bars. This depends on assumed resistances and must be measured. The overspeed unit now has its own battery feed, away from its converter feed.
- My frequency check of the final data: 82 pipe spans, none outside the rule.
- G1 to G8 are closed in the data.

3D check (08:05 UTC, as-drawn file and four-view pictures; I did not turn the live models): pipes, looms, units and sensors match the data, apart from nine small listed differences, which I accept. G1 to G8 are closed in the drawing too.

**G9, Major, open, new.** The aft boxes on the upper deck (about 10 kg) have no cross member. Their inner spacers and the reservoir rest only on the 1.2 mm sheet, 260 mm between the beams. At 6 g times 1.5 a simple beam formula gives about 700 MPa and 90 mm for a flat sheet, so it would fail. A base plate from beam to beam, as stiff as 8 mm of aluminium, gives about 16 MPa and 0.3 mm. I missed this in the first check of the data.

**G9 corrected in the data (08:02 UTC).** A hollow ribbed plate now runs from beam to beam under all aft boxes. I get 17 MPa and 0.26 mm at 6 g times 1.5. It stays open until the drawing is checked.

**G9 closed in the drawing (08:06 UTC models).** The base plate, the raised boxes and their pipes match the data.

## Final status of the outside layout review, 2026-12-27
All nine findings (G1 to G9: 5 Major, 4 Minor) are closed for this concept stage, with the same meaning of closed as above.

Open for the next stage:
1. Temperatures: bay air during running (70 C) and after shutdown (90 C) is assumed. It decides whether exciters, contactor box and deck stay within limits.
2. Contactor and fuse resistance, and the heat path to the cold plate, must be measured.
3. Frame and vibration analysis of the deck, base plate, posts, both rings, longerons and lower frame, with engine and mount loads. Only hand checks exist.
4. Pipe vibration: the clamp rule assumes straight pinned spans and a slowest steady speed of 60%.
5. The 1.8 mm gap between heat blanket and deck needs a tolerance and movement check.
6. Fire seals for the two new bulkhead openings, and the fire shroud with its stiffening beads interrupted at the name.
7. Position of the battery and its plug is assumed. Last leads, earth straps and fasteners are not drawn.

## Design Revision 4.2 (TG200 core and protection, review of 2026-12-27)
Checked from the data and scripts in turbogen2-design-r4.2, with my own calculations. No 3D model of 4.2 exists yet.

| No. | Severity | Finding | Evidence | Needed |
|---|---|---|---|---|
| H1 | Major | The 24 per turn excitation is not removed. | Both burner liners have 24 primary and 24 dilution holes (outer in the 4.2 data, inner in the 3D script). These jets print a 24 per turn temperature pattern on the gas just ahead of the turbine. The second rotor edge mode lies at 23.2 to 25.2 per turn. | 16 or 32 holes per row, on both liners, with the same area. 32 stays about 20% or more from every rotor 1 to 3 mode of the beam model; for one row of 24 x 10.5 that is 32 x 9.1 mm, for 24 x 9 it is 32 x 7.8 mm. Recheck jet depth. |
| H2 | Major | The alternator dampers give too little damping. | The formula uses one 14 mm land, but a 1 mm deep groove at mid land splits it into two of about 6.25 mm. Damping then falls from 1,400 to 3,350 N s/m to about 250 to 600 (half of that if the film cavitates). The design minimum is 1,000. At the critical speeds the shaft moves 25 to 60 um, up to 118 um with cavitation, against an 80 um gap. | Feed at one end of the land without a mid groove, or seals, or a smaller gap; then rerun the response. |
| H3 | Major | Nothing holds the alternator bearings along the shaft. | Cage land, bars and flange all have a 62 mm bore, so neither outer race has a shoulder, clamp or spring seat. The 150 N spring, the 0.5 mm stops and the locating rear bearing cannot work as described. | Shoulder and retainer at the rear, spring seat and stops at the front, in the data before drawing. |
| H4 | Major | The two fast trips for a parted shaft are not independent. | Speed difference and acceleration both run in the overspeed unit and both use the same three rear probes. A hidden fault in that unit removes both and the rear speed trip. Without any trip the turbine passes 137% about 0.5 s after the shaft parts (sea level hot day). | Run one of them in the controller, from the isolated repeat of the rear speed signal. Correct the README. |
| H5 | Minor | Front cage bolts do not fit. | Cage flange face at x 7.0, front cover from x 2.5 to 6: 1 mm for M4 heads. | Countersunk screws, or move the cover. |
| H6 | Minor | The core cages would still be too stiff as drawn. | The flange starts 24 mm from the bearing, the new slots end at 25.5. The bars then end at 24: about 49 MN/m by FE, not 39. | Start the flange behind the slot, and state it in the data. |
| H7 | Minor | The acceleration trip may fire in a surge. | If the compressor load falls to 20 to 30% while the rectifier has dropped its load, I get 39 to 40%/s, above the 35%/s limit. | Show the margin with the surge logic, or raise the limit or confirm time; a parted shaft gives up to 80%/s. |
| H8 | Minor | A blocked fuel filter feeds dirt to 0.20 mm pilot holes. | The filter has a bypass. | Last-chance screens at the pilot ring or injectors. |
| H9 | Minor | Old text is left in the data. | critical_parts.shaft_failure (107%, 110%, 115%), model_notes (8 pilot tips). | Update. |
| H10 | Minor | The lining recess thins the impeller shroud. | 1.5 mm out of 3.5 mm drawn. | Add thickness behind, or check stiffness against the 0.47 mm clearance. |

Checked and agreed:
- Overspeed peaks: my own integration gives 116.6, 122.2, 112.1 and 118.3% for the main cases. The 122% case needs both valves to be slow, because one closed valve stops the fuel. With the valve timing test I accept it for this stage.
- Bearing cage stiffness by FE: 14.6 MN/m (alternator), 39 and 41 (core), and about 82 and 100 for the old drawn core cages. That was a real error which earlier reviews, including mine, missed. Stress of the core bars at the 0.15 mm stop is about 830 MPa against 1,100.
- Containment 7 / 8 / 9 mm: just enough up to 112% speed by the same energy method. Impact analysis still needed.
- Inlet loss at the inlet, creep margin 1.28 with directionally solidified blades, 16 pilots by themselves, battery sum.
- Liner cooling: plausible as a hand estimate. The dilution air falls by about a third on the outer side, so the exit temperature pattern needs analysis.

Status before the corrections: H1 to H10 open. See the next section.

## Check of the Design Revision 4.2 corrections, 2026-12-27
Checked in the data (no 3D model yet). Closed means closed for the concept stage.

| No. | Status | Basis |
|---|---|---|
| H1 | Closed | 16 holes per row in both liners. On the beam model 16, 32 and 48 per turn stay clear of the strong modes; 48 is about 5% from the first rotor 1 edge mode (weak). |
| H2 | Closed | One-piece land with the feed beside it. My response run gives 15 um at the lowest damping, 1,043 N s/m, and 3 um at the highest. |
| H3 | Closed | Shoulder, ring nut, spacer, spring and stops are defined and the stack can be assembled. |
| H4 | Closed | One fast trip and a 105% trip in each unit. The three rear probes stay common, and this is stated. |
| H5 | Closed (82 mm circle now in the data) | Cover gap is now 2.5 mm, but M4 countersunk heads are about 7.5 to 9 mm wide on an 86 mm bolt circle in a 94 mm flange: no edge left. An 82 mm bolt circle leaves about 2 mm. |
| H6 | Closed | My FE run: 39.9 (front) and 39.8 MN/m (rear); 910 MPa at the damper stop against 1,100 yield. |
| H7 | Closed | 47%/s against 40 in a surge and 54 or more for a parted shaft at 200 kW. Below that power the 3% trip covers it. |
| H8 | Closed | Screens without bypass before the pilots; bypass opening blocks the next start. |
| H9 | Closed | No old text found. |
| H10 | Closed | 3.0 mm titanium behind a 1.0 mm lining; largest rub 0.5 mm. |
| H11 | New, Minor, closed (row now at x 518, 3.5 mm behind the slot) | The larger outer primary holes (11.0 mm at x 515) start at x 509.5, only 0.5 mm behind the first film slot exit at x 509. Move the row about 3 mm aft or the slot forward. |

Next stage: combustor analysis (jet depth of the larger holes, exit pattern, wall temperature), 3D blade modes, containment impact analysis, a bearing maker's check of the alternator bearings when a 6 g load exceeds the 150 N spring, and the shrink fit of the damper sleeve at temperature.

Status: H1 to H11 closed in the data for the concept stage. The 3D model of Revision 4.2 is still to be drawn and checked.

## Check of the Design Revision 4.2 3D models, 2026-12-27
I ran the drawing scripts again. For both saved models, the assembly file and every changed part I compared are identical to my output. Read against the 4.2 data: cages, dampers, sleeves, nuts, spring, spacer, screws, cover recess, liner holes and slots, pilots, containment ring, shroud lining and materials all agree. I did not repeat the overlap and gap checks; those results are the drawing thread's.

| No. | Status | Finding | Needed |
|---|---|---|---|
| I1 | Closed (was Minor) | Both igniters stand in the front edge of a primary air hole (clock 45 and 225). The cold air jet blows over the spark, which can spoil starting. Revision 4.1 had the same fault with 24 holes, and I missed it then. | Turn the outer primary row by half a pitch (11.25 degrees), so the igniters stand midway between two holes. The igniters and their cables stay in place. Confirm in the combustor analysis. |
| I2 | Closed as a concept (was Minor) | The rotor angle sensor had to move, and the new place is only in the drawing. It reads the coupling hub, which has no magnet or target. | Put the drawn position in the data and define a target on the hub, fixed in angle to the alternator magnets. |
| I3 | Closed (was Minor) | The two alternator oil feed pipes are now 2.0 mm apart (was 3.3). | At least 3.3 mm again, for example by moving the branch of the front feed; 5 mm is the aim. |

Accepted as drawn: lining run on to radius 109, pilot screen position. Note: the 3 mm damper feed hole is wider than the 1.5 mm groove and cuts 0.75 mm into the land at one point; the effect is negligible, a 1.5 mm hole would avoid it.

### Second save, 2026-12-27, 13:02 UTC
I ran the new scripts again: the changed parts and the assembly files of both saved models are identical to my output.
- I1: both primary rows are turned by 11.25 degrees; igniters, bosses, case holes, boots and leads are at x 518, midway between two holes.
- I2: sensor position and target are in the data. The magnet gaps of the target line up with those of the alternator rotor. My hand estimate for the 1 mm Inconel 718 rim is about 560 MPa at rated speed and 805 MPa at 120%, below its yield of about 1,030 MPa. Field strength, magnet cracking and hub balance are for the next stage.
- I3: 5.4 mm between the two oil feeds.
- One text difference: the sleeve feed holes are drawn 1.5 mm, as I asked; the data still said 3 mm at this check.

**Status of Design Revision 4.2: H1 to H11 and I1 to I3 closed for the concept stage. No finding is open.** The next-stage list above still applies. Overlap and gap checks are the drawing thread's; I did not repeat them.
