# Structural design · Volume II

[Reviewed thesis](TurboGen2_Structural_Thesis.pdf) · [General arrangements](TurboGen2_Structural_Drawings.pdf)

Run from this folder with Python 3.12 and NumPy. `python dynamics.py` regenerates the calculation tables. `python make.py` also writes both PDFs using ReportLab and Windows Calibri, Georgia and Consolas. The manuscript contains rounded interpretations for revision C. Recheck the prose and drawing geometry when changing model inputs.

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
