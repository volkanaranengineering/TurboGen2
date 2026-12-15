# Matched titanium compressor study

[Seven-page report](TurboGen2_Compressors.pdf) · [Rated comparison](comparison.csv) · [Transient summary](duty.csv)

The TG200 and TG400 folders each contain an independent matched Simulink model, a centrifugal compressor map in compressor.csv and a copy of the prior cooled turbine map in map.csv. The archive preserves ../aero as the comparison baseline.

## Reproduction

Keep the repository tree intact and work on a copy. Regenerating files replaces the corresponding study outputs.

1. In compressor run `python build.py`, `python prepare.py` and `python variants.py` with Python 3.12. The first builds nominal maps. The second derives the projects from ../aero. The third prepares the sensitivity maps and MATLAB batch scripts.
2. Use Windows x64 with MATLAB R2018b, Simulink and NASA T-MATS v1.3.3 installed separately. Set TMATS_ROOT to its Trunk directory. For each project use a fresh MATLAB session in TG200 or TG400. Run `matched_batch` and then in a separate session `variant_batch`. Both exit MATLAB on completion. Capture the command window with the MATLAB -logfile option to inspect diagnostic warnings.
3. For interactive inspection run `load_design` from the project folder and open TG200_Matched.mdl or TG400_Matched.mdl. The saved trim is the 20,000 ft ISA +20 °C point.
4. In compressor run `python review.py` and `python report.py`. The latter requires ReportLab, Calibri and Consolas. Narrative and fixed annotations apply to this revision.
5. The original NASA notices, local MEX modules and rebuild helpers are preserved. Use the parent project setup guidance if recompiling.

## Results and interpretation

- compressor.csv has 12 corrected speed lines and 21 Rline points per speed. Flow is corrected kg/s. Pressure ratio and efficiency are total-to-total. SI units apply unless a suffix states otherwise. Map velocities, temperatures, pressures and specific energies are at reference conditions. beta1 is relative angle magnitude. The nominal slip and loss parameters are study assumptions.
- stations.csv replays the actual rated points. Station 1 is the eye, 2 the impeller discharge and 3 the diffuser exit. Angles in degrees are magnitudes. Cr3 and Cu3 use constant diffuser width and angular momentum conservation. Diffuser loss is prescribed. It is not a shock-resolving model.
- steady.csv contains 19 trims and envelope.csv contains 105 rated matches using T-MATS properties and map interpolation. thermal.csv reuses the six-row thermal model in ../aero. Variant IDs 0 through 3 denote nominal, slip 0.89, slip 0.93 and diffuser loss 0.264. Each sensitivity.csv includes 60 matches.
- Each native duty directory contains trajectory.csv, cooling.csv and checks.json. The atmosphere flag fails at cold sea level and both hot-ceiling time steps. Power caps are infinite. run_excerpt.txt preserves the native diagnostic and inlet messages from the original runs.
- T-MATS uses the Rline 1 edge as an auxiliary surge lookup. The maximum corrected flow on that edge is about 2.034 / 4.067 kg/s. The hot-ceiling operating flow is 2.207 / 4.414 kg/s, inside the main maps but outside this auxiliary lookup. Disregard SPR and proxy_margin_pct for stability assessment. A physical surge boundary needs independent evidence.
