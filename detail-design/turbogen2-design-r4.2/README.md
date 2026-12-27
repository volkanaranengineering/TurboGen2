# TG200 Design Revision 4.2

Corrects the design errors found when the Turkish report was reviewed (`../turbogen2-report-review/findings.md`), and adds the outer burner liner cooling. TG200 only. First-pass concept: calculated only, not checked by a qualified engineer, not for manufacture.

- `TG200-core-r4.2.json`: full core data (replaces 4.1). `TG200-systems-r4.2.json`: full systems data (replaces Revision 4 externals). `changes-r4.2.json`: only what changed, by 3D part name, with parts list changes.
- `scripts/make_r4_2.py` writes all three. `overspeed_r4_2.py`: protection at all 55 points. `performance_r4_2.py`: cycle with the inlet loss at the inlet. `checks_r4_2.py`: blades, containment, alternator support, liner, battery. `cage_fe.py`: cage stiffness, needs gmsh and scikit-fem. They read the Revision 3, 4 and 4.1 folders and the solver beside this one.

| Point | Before | Revision 4.2 |
|---|---|---|
| Overspeed, only the speed trip works (parted shaft, sea level hot day) | 118.3% | 116.6% |
| Same, and the valve also slow (200 ms) | 123.8% | 122.3%, only if both valves are slow; valve time is now measured at each stop and a slow valve blocks the next start |
| Parted shaft, any of the two fast trips | 112% | 112%, one fast trip in each of two separate units (3% difference in the controller, acceleration in the overspeed unit); the three rear probes are common |
| Blade casting | calculated as DS, bought equiaxed | DS in both; creep margin 1.28 |
| Second rotor edge mode against 24 per turn | meets near 43,400 rpm | 24 per turn removed: 16 equal pilots instead of 8, and 16 instead of 24 air holes per row in both liners |
| Containment ring | 6 / 7 / 8.5 mm | 7 / 8 / 9 mm (needed 6.6 / 7.5 / 8.4) |
| Alternator bearing cages and dampers | not designed | designed as cartridges: cage 14.6 MN/m, one-piece damper land with 0.06 mm gap, shoulder, ring nut and preload spring |
| Core bearing cages (found during this work) | drawn bars give about 82 MN/m | narrower bars and flange behind the slots, about 40 MN/m as the rotor design needs |
| Outer burner liner | 990 to 1,070 C, no cooling | about 850 to 910 C with film slots, ribs and coating |
| 28 V battery | 145 Wh | 250 Wh |
| Impeller shroud | titanium against titanium | 1.0 mm abradable lining, 3.0 mm titanium left |

Reviewed independently on 2026-12-27; findings H1 to H11 and I1 to I3 in `../turbogen2-review-r3/findings.md` are worked into this version.
