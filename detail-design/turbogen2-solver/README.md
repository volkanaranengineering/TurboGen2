# TurboGen2 cycle solver

Steady matching of the TG200 and TG400 cycles in Python 3.10 or later. It needs only NumPy and replaces the MATLAB R2018b steady solver (`cycle_400.m`, `verify_envelope.m`, `trim_electric.m`). The Simulink transient model is not ported.

```
python -m tgcycle TG200                        # 105-point rated envelope
python -m tgcycle TG200 --turbine-points -3    # turbine three points less efficient
python -m tgcycle TG400 --load 0.5 --out half.csv
python -m unittest                             # compare with the archived MATLAB results
```

```python
from tgcycle import Machine, Ambient, solve
m = Machine.load("TG200", d_eta_turbine=-0.03)
s = solve(m, Ambient(altitude_ft=20000, isa_offset_C=20))
s["fuel_kg_h"], s["T4_K"], s["valid"]
```

## Files

- `tgcycle/data/TG200.json`, `TG400.json`: every machine input in one file, exported from `refined/TG*/final_design.mat` at commit c13538f
- `tgcycle/gas.py`: NASA T-MATS gas properties (Apache License 2.0, see `LICENSE-TMATS.txt`)
- `tgcycle/solver.py`: gas path and matching; `electrical.py`: alternator, rectifier, cable
- `tests/reference/`: archived MATLAB tables used by the tests

## Limits

- Static inlet only, 0 to 20,000 ft. No ram, inlet loss or installation loss yet.
- Results carry `valid`. Below about half load the turbine leaves its map and `valid` is false.
- Agreement with MATLAB shows the port is faithful. It does not validate the maps, which are uncalibrated estimates.
