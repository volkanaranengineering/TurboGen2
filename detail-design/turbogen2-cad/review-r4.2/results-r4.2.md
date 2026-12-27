# TG200 Design Revision 4.2 as drawn, 2026-12-27
First-pass concept, not for manufacture. Revision 4.1 plus the changes in turbogen2-design-r4.2/changes-r4.2.json. All listed geometry and materials are drawn. Lengths in mm; clock = degrees from +y (left) toward +z (up).

## Chosen in the drawing
- Pilot screen: in the straight pilot pipe right behind the staging valve, x 420 to 456, y 200, z -343, body 20 diameter, element 11 x about 29.5 (10 cm2). Two pipe nuts undo it from below; nearest part is the valve block, 3 mm.
- The core cage slot width is set so the bars are 3.4 / 3.5 wide at half thickness, same for the 2.3 bars of the alternator cages.

## Changed after the independent check (second save, 13:02 UTC)
- Primary hole rows, outer (x 518) and inner (x 524), turned by 11.25 degrees, midway between the injectors. Dilution rows stay in line with the injectors.
- Igniters, bosses, case and shroud holes, boots and lead ends at x 518, clock 45 and 225, each in its own 9 hole in the outer liner, 4.5 behind the first film slot. Boss edge to pilot ring leg and neighbours clear; igniter to pilot ring 3.1.
- Front alternator oil feed at y 24: 5.4 to the rear feed (from the pipe centre lines), 5.0 to the scavenge pipes. The branch sat on the bend of the main pipe, so it is drawn with a small tee body (11 diameter, 11.5 long).
- Rotor angle sensor: foot at clock 225, radius 49 to 61, arm at x 264 to 268. Target: four magnets x 264 to 268, radius 22 to 26, in an Inconel 718 rim x 263 to 269, radius 21 to 27, set in the coupling hub; 1.5 to the sensor. Magnet radii, side walls and magnet material (Sm2Co17) are the drawing's choice, concept only. The arm sits 3 behind one cage screw, so the sensor comes off first.
- Damper feed holes in the sleeves 1.5 instead of 3, as the reviewer asked, so they do not cut the damper land; 3 in the end bell. The data still says 3.
- Shroud lining to radius 109, accepted.

## Not drawn
Drillings from the oil galleries to the damper feed holes; the 0.5 shim and the stops of the front bearing (drawn in the nominal position); wave spring shape; threads; inner fuel passages and the 75 micrometre pilot inlet screens; liner coating.

## Checks, both models
- No overlaps except the vane ends in the nozzle rings (as before). Loose parts only the known ten (balls, ball cages, winding, sliding fire plates).
- Gaps to turning parts, on the faceted mesh: nozzle lands 0.09, impeller to diffuser 0.10, impeller to lining 0.35 (0.47 in the exact shape), blade tips 0.48; unchanged. Rotor to the new alternator cages 5.2 or more, coupling to sensor arm 1.2 on the mesh.
- The 0.06 damper film is too thin for the mesh check; it is set by the drawn diameters 66.40 and 66.52.
- Pipes: only the front alternator feed moved; others unchanged.
- Model mass 191.76 kg with radiator (190.18 at Revision 4.1). Table: TG200-part-masses-r4.2.csv.
Not checked: strength, vibration, flow, heat. TG200-systems-r4.2-as-drawn.json is the systems data used; it does not hold the screen or the moved sensor.
