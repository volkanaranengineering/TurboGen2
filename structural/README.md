# Structural design · Volume II

[Reviewed thesis](TurboGen2_Structural_Thesis.pdf) · [General arrangements](TurboGen2_Structural_Drawings.pdf)

## Revision D · Transient rotor dynamics

Appendix F compares startup and shutdown under the previous reference settings and selected bearing targets. The grid minimises peak orbit as a fraction of available clearance subject to a 15% forward-crossing separation screen. The targets refer to each assembled support. The best damping lies at the search ceiling. Bench measurement and thermal validation remain open.

| Machine | Core stiffness MN/m | PMA stiffness MN/m | Both modules kN s/m | Smallest gap in 144 sensitivity ramps, µm |
|---|---:|---:|---:|---:|
| TG200 | 40.00 | 80.00 | 10.00 | 161.4 |
| TG400 | 56.57 | 113.14 | 14.14 | 223.1 |

The speed histories are prescribed half-cosine ramps. The core gap budget includes static sag, eccentricity, a fixed adverse thermal state, speed-dependent elastic closure and a sum of unbalance response magnitudes. A further 100 K stationary temperature decrease at unchanged rotor growth leaves only 25.7 and 31.8 µm at R3. The PMA uses a separate thermal allowance. These calculations cannot qualify hardware.

### Reproduce the calculations

Run from this folder with Python 3.12, NumPy and a matching 64-bit GCC with C99 complex support. The PDF generator uses ReportLab and Windows Calibri, Georgia and Consolas. The build regenerates the CSV outputs.

```powershell
python dynamics.py
gcc -O3 -std=c99 -shared -static-libgcc sweep.c -o __pycache__/sweep.dll
python transient.py
python validate_sweep.py
python make.py
```

The first command also creates the Python cache directory in a normal Python environment. Only the transient calculation needs the compiled library. With the committed transient tables, running `python make.py` checks the saved results and builds both PDFs. Recheck the manuscript interpretations and drawings when changing inputs.

| Files | Contents |
|---|---|
| transient.py, sweep.c | Modal projection, multi-plane rotating-frame integration and support grid |
| bearing_grid.csv, bearing_selection.csv | All 280 candidates and four winners. r and c are unscaled grid values. K_MNm and C_Nsm are per-support values |
| transient_results.csv, sweep_history.csv | Baseline and chosen results by station. Histories include 50 ms samples and the exact sampled orbit and gap extrema. Reaction columns are shared by all stations in the module |
| sensitivity.csv | Time step and mode checks plus adverse ramps with twice the nominal unbalance per plane |
| validate_sweep.py, transient_accuracy.csv, clearance_bounds.csv | Automated checks, convergence and added thermal-debit results |
| dwell_check.csv | Five-second time-domain holds against full harmonic solutions |

### Structural inputs and steady calculations

The input revision is [5b96126](https://github.com/volkanaranengineering/TurboGen2/tree/5b96126177b4b9cfc6c18bf1d6b04e7a3852e2da). Each rating uses final design data, mechanical layout B equipment, refined compressor and turbine geometry, 105 steady points and six archived trajectories. No MATLAB installation is needed to reproduce these structural calculations.

| Files | Purpose |
|---|---|
| model.py | Geometry, annular mass, radial disc elements, bending beams, torque and pressure loads |
| dynamics.py | Free-bore and thermal verification, gyroscopic beams, harmonic response, two-inertia twist model |
| verification.csv | Uniform annulus and thermal checks. Midpoint and recovered edge errors refer to the exact bore stress |
| crossings.csv | Forward 1× speeds in rpm. MNm is per-bearing MN/m, base is the unscaled TG200 value, bare omits coupling mass |
| campbell.csv | Whirl branches in cycles/min at 300s MN/m. B columns give backward magnitudes |
| response.csv | Orbit radii in micrometres for 1 g mm. F1 and F2 are mathematical dwell cases, including roots above operating speed. Blank check_pct means no full-system comparison. PMA source and aft both refer to stack centre |
| torsion.csv | Torsional spring sensitivity. Klow and Khigh bound the stiffness interval for a 1× coincidence |
| review.py | Benchmark comparison, tip clearances, material inventory and numerical checks |
| summary.csv, audit.csv | Package results, mass reconciliation, shaft engine comparison, joint loads and stored energy |
| mass.csv, materials.csv, stations.csv | Part envelopes and masses, alloy allocations and axial dimensions |
| wheels.csv, profiles.csv, mesh.csv | Disc cases, through-radius stresses and uniform-disc verification |
| blades.csv, clearance.csv, modes.csv | Taper sensitivity, radial gaps and equivalent synchronous speeds |

The calculations use SI units with dimensions exported in mm, inertia in kg m², forces in N, moments in N m, pressure and stress in MPa, speed in rpm, blade tip speed in m/s and support stiffness in N/m. In mass.csv, purchased boxes use width and height in the diameter fields. The axial coordinate is the mass centre, averaged for paired items. Fittings are distributed.

The simulated review is internal. The 110% speed case, 6 g load and thermal rises are sensitivity cases. The models do not establish hardware life, safe operating limits or manufacturing tolerances.
