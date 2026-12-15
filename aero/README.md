# Three-stage cooled axial turbines

[Design report](TurboGen2_Aerodynamics.pdf) · [Rated comparison](comparison.csv) · [Native duty summary](duty_summary.csv)

The TG200 and TG400 projects retain the titanium compressor, Inconel 718 turbine concept and PMA of mechanical layout B. Rotor inertia stays fixed for comparison. The aerodynamic spans supersede the earlier estimates for this study only. Recalculate mechanical loads and life before committing to the revised dimensions.

## Run order

Keep the repository tree intact. The archived inputs in ../final and ../mechanical are required. Use a working copy because regeneration overwrites generated files.

1. In aero run `python meanline.py` with Python 3.12. This builds reference.csv, rows.csv and map.csv for each size. Power and temperature columns in map.csv are evaluated at reference inlet conditions.
2. Run `python prepare.py` to derive the two cooled Simulink models and solver files. Edit prepare.py and matlab/ for durable changes.
3. Use Windows x64, MATLAB R2018b, Simulink and a separate T-MATS 1.3.3 installation. Set TMATS_ROOT to its Trunk directory. Use a fresh MATLAB process with the current directory set to aero/TG200 or aero/TG400. Run `aero_batch` in each folder. Then run `loss_batch` separately in each. Both batch functions close MATLAB on completion. Local MEX files and NASA notices follow the parent project.
4. For interactive use in either project, run `load_design` and open TG200_Cooled.mdl or TG400_Cooled.mdl. The saved design is the 20,000 ft ISA +20 °C trim. Use `run_duty(200,'hot')` in TG200 or `run_duty(400,'0_0')` in TG400 to repeat an individual run after setting the library path.
5. In aero run `python thermal.py` and then `python report.py`. PDF generation uses ReportLab and Windows Calibri and Consolas fonts. The tables and headline figures describe this revision. Review narrative and fixed annotations if inputs change.

## Data conventions

- rows.csv uses axial angle reference, absolute vane and relative rotor angles. Hub and tip values are diameters. Each row's flow includes its coolant.
- map.csv is speed-major with pressure ratio varying fastest. Use speed, ratio, Wcorr_kg_s and eta. Speed is corrected speed divided by reference nc. install_map.m converts kg/s to lb/s. The effective efficiency already reflects staged work and mixing. Keep the 5.5% native bleed and full inlet return enabled.
- steady.csv holds 19 individual trims. envelope.csv holds 105 independently matched rated states using T-MATS gas properties and component maps. The 45 sensitivity.csv cases per unit change efficiency at fixed capacity.
- thermal.csv holds six rows per rated state. Metering areas are equivalent nozzle areas evaluated against row exit static pressure. Row-average temperatures and the 922 K comparison are preliminary screens.
- Each native run includes trajectory.csv, cooling.csv and checks.json. Hot means 20,000 ft ISA +20 °C. Other names use altitude in feet and ISA offset in °C. The atmosphere flag fails at cold sea level and the hot ceiling. The power_caps check uses infinite bounds and establishes no hardware rating.
- The fuel comparison is sensitive to assumed losses. No turbine rig data, durability substantiation or calibrated cooling network is included.
