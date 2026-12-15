# Mechanical preliminary design

[Report](TurboGen2_Mechanical.pdf) · [Cutaway sheets](Cutaways.pdf) · [TG200 radial](TG200_A.svg) · [TG200 staged](TG200_B.svg) · [TG400 radial](TG400_A.svg) · [TG400 staged](TG400_B.svg)

A is a like-for-like single radial wheel study. B is a three-stage axial alternative using the same Ti-6Al-4V compressor, Inconel 718 hot components and two-pole PMA. All mass estimates are dry. The component comparison supersedes the earlier airflow proxy for mechanical review. Neither layout has a demonstrated weight credit or qualified rating.

## Reproduce from this directory

1. Run `python design.py` with NumPy installed. This regenerates the paired bills, dimensional summaries, stage stresses, simplified shaft modes and polar inertia estimates from the archived optimized and baseline outputs.
2. In MATLAB R2018b, run `bleed_study` for the 40 steady sensitivity points. For the two changed-inertia Simulink runs, use `inertia_batch` in a dedicated session. Both *_batch functions/scripts exit MATLAB. Use the same T-MATS v1.3.3 installation, libraries and MEX prerequisites as the parent project.
3. Run `python report.py` with NumPy, ReportLab, pypdf and Windows Calibri and Consolas. This reruns the mass calculations and writes the report, the two-page cutaway set and four standalone SVG drawings. Review fixed narrative and callouts if inputs change.

## Evidence

- components.csv lists mass for the entire named line. OD or width, ID or height and axial length are in mm. Repeated parts show per-part dimensions. Distributed allowances have illustrative envelopes. Multipliers use s = sqrt(kW/200).
- mechanical_summary.csv, mass_audit.csv and stages.csv cover both original and optimized builds. Solid disc webs include integral centers. The shaft mass excludes the axial widths already counted by solid discs. A uniform hollow shaft is retained in the bending approximation with point masses corrected to avoid double counting.
- lateral_modes.csv contains undamped beam estimates with rigid or finite radial supports. Shaft and PMA are modeled separately. Flexible coupling, gyroscopic, thermal, bearing life and critical-speed response analyses remain open.
- bleed.csv uses the archived optimized maps with unrecovered compressor extraction and turbine efficiency sensitivity. Matched solutions over the T4 limit remain visible. Bleed is not a prediction of the actual cooling circuit.
- inertia.csv uses uniform annuli for the rotating mass lines. inertia_run.csv and the TG*_inertia folders record revised-inertia simulations at the original hot-ceiling load cycle. The electrical and gas-path maps are unchanged. The checks concern numerical behavior and command tracking. The original hot inlet offset remains applicable, and no shaft power caps were imposed.

Component fills, wall thickness, stage loading, package allowances, bearing support stiffness and service envelopes are assumptions. No drawing is a manufacturing definition. References and limitations appear in the report.
