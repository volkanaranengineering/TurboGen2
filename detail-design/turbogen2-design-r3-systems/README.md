# TurboGen2 Design Revision 3: systems

Fuel, oil, cooling, control, starting, sensors and auxiliaries added to the Design Revision 3 core machine in `../turbogen2-design-r3-core/`. Corrected after the independent review (findings S1 to S15). First-pass concept: not checked by a qualified engineer and not for manufacture.

- `TG200-systems-r3.json`, `TG400-systems-r3.json`: components, lines, sensors, actuators, results, mass
- `parts-r3.csv`: component list for TG200
- `scripts/`: calculations (numpy, scipy; need `../turbogen2-design-r3-core/` and `../turbogen2-solver/`)

| Script | Purpose |
|---|---|
| `base.py` | Cycle solver with compressor bleed, oil and fuel properties |
| `fuel.py` | Flow range, pressures, pump, nozzles, fuel heater |
| `oil.py` | Bearing heat, jets, pumps, tank, cold start |
| `cooling.py` | Radiator, fans, coolant pump, oil cooler |
| `protect.py` | Start, overspeed, brake resistor, bleed valves |
| `inlet.py` | Air inlet duct, icing heat, pressure tubes, rear speed probe temperature |
| `systems.py` | Parts, positions, lines, sensors |
| `export.py` | Totals, clash check, output files |

Run `python scripts/export.py`. The clash list it prints also names pipes that join each other or a case port on purpose.
