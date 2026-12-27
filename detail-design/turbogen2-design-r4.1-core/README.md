# TG200 Design Revision 4.1: core machine

Revision 3 core machine with the changes approved on 2026-12-27. TG200 only. External layout stays as in `../turbogen2-design-r4-externals/`. First-pass concept, not checked by a qualified engineer and not for manufacture.

- `TG200-core-r4.1.json`: full core data. `changes-r4.1.json`: only what changed, by 3D model part name.
- `scripts/make_r4_1.py` writes both. `scripts/checks_r4_1.py` holds the hand checks.

Changes
1. Alternator bearings 35 x 62 x 14 (were 32 x 62 x 14), same part as the core bearings. Shaft shoulders added. Coupling seat stays 32 mm.
2. Burner liners HAYNES 230 with thermal barrier coating, dome HASTELLOY X.
3. All three nozzle rings MAR-M 247, cast in one piece with their vanes as half-rings. Tip shrouds 1 and 2 HAYNES 230.
4. Stretch bolts and drum flange bolts Inconel 718; hot flange bolts Waspaloy; other bolts A-286.

Open: film cooling of the outer liner (needed even in HAYNES 230), turbine tip clearance with the new shroud alloys, alternator bearing preload, nozzle casting trials, TG400 not checked for the same points.
