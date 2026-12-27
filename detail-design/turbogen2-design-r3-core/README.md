# TurboGen2 Design Revision 3: core machine

Rotor, turbine, cases and cycle, corrected after the independent review. Replaces Design Revision 2 (not kept in this repository). Fuel, oil and control systems are in `../turbogen2-design-r3-systems/`. First-pass concept, not checked by a qualified engineer and not for manufacture.

- `TG200-core-r3.json`, `TG400-core-r3.json`, `turbine-rows-r3.csv`, `TG200-rotor-section-r3.png`
- `scripts/`: as Revision 2, plus `surge.py` (surge margin) and `shaft.py` (shaft failure and joint stress), `inducer.py` and `inducer3d.py` (impeller blade modes)

Changes from Revision 2: 4% more turbine flow capacity and 92% rated sea-level speed (surge margin), core bearing cages 40 MN/m on TG200 (bending critical speed), rear speed pickup and critical-part list (shaft failure), second rotor blade slightly stiffer.

Front bearing struts (`scripts/struts.py`, hand check with the real tapered section and oil drillings): five, x 311 to 355, 18 mm thick on TG200. 754 MN/m; critical speeds 0.293, 0.661, 1.306 of rated. Stress under assumed loads 90 MPa (TG200) and 106 MPa (TG400); the reviewer gets 106 and 120, use those. Stress peaks at the drillings and heat stress are not included.

Engine case and alternator motion: `scripts/case_dynamics.py`. Inlet walls to the impeller eye: `scripts/eye.py`, also `impeller.inlet_contour` in the JSON.

Impeller inlet disturbance limit (`scripts/inducer_forced.py`) and rear axial movement (`scripts/axial.py`): 3, 4 and 6 per turn each at most 1% of mean axial velocity (target 0.5%); rotor moves up to 1.5 mm either way at x 862 on TG200, so the rear nut is 8 mm wide and a closed cover replaces the aft labyrinth.
