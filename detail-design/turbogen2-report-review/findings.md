# Design errors found while reviewing the Turkish report, 2026-12-27

Found in Design Revision 4.1 by five separate AI reviewers. No qualified engineer has checked them. They are listed as found; Design Revision 4.2 corrects them, see `../turbogen2-design-r4.2/README.md`, and the check of the corrections is in `../turbogen2-review-r3/findings.md`.

- **D1 Overspeed** calculated only at the 20,000 ft hot point. protect.py uses fixed 443-446 kW. Rerun over 55 points; review valve time and trip level.
- **D2 Blade alloy condition**: DS data, equiaxed parts. Choose DS castings or redo creep and vibration.
- **D3 Rotor 2 edge mode crosses 24 per turn** in the full-power range. Finite element check, then retune blade or change pilot count.
- **D4 Containment ring** sized for lighter blades than drawn.
- **D5 Alternator bearing cages and dampers** (15 MN/m) are in the design and oil budget but not in the parts list or models.
- **D6** mean_gas_C in the 4.1 core file lacks systems loads; inlet loss is booked after the compressor.
- **D7** 28 V battery and load list lack oil tank heating, cold start and P2 heaters. Phase current sensors +-800 A against 748 A peak. Converter input 450 V leaves 4% over 432 V.
- **D8** Rear alternator bearing sensors and oil feed at x 238, bearing at x 236.
- **D9** Parts list: vendor GF Novazzano now CPP; Liberty Speciality Steels (first choice for 4340) reported in liquidation, name a second source; reviewer doubts AMS 5599 for manifold tube and AMS 4031 for 2219-T87 (not looked up).
- **D10** Titanium impeller beside titanium shroud: titanium fire risk not addressed; needs a rub layer. 718 parts behind stage 3.
