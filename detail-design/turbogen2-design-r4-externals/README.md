# TG200 Design Revision 4: externals

New placement, supporting structure and routing outside the engine. Engine and system sizing are those of Design Revision 3. TG200 only; TG400 stays at Revision 3. First-pass concept: not checked by a qualified engineer and not for manufacture.

- `TG200-systems-r4.json`: same form as Revision 3 (components, lines, sensors, results, mass) plus `externals`: structure, clamps, spans, moved, new and removed items, comparison, open points
- `parts-r4.csv`: component list
- `scripts/externals.py`: all changes against `systems.py`; `route_check.py`: gaps; `structure_check.py`: structure gaps, masses, deck loads; `clamps.py`: clamp points and span rule; `heat_check.py`: deck and exciter temperatures, brake dump; `export_r4.py`: writes the files (needs `../turbogen2-design-r3-core/` and `../turbogen2-solver/`)

Axes in mm: x aft from the front face, y left, z up. Clock degrees from +y toward +z.
