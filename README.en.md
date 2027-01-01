# TurboGen2 · Gas turbine electric power

**Current design: TG200 Design Revision 4.2 · 27 December 2026** · [Detail design files](detail-design/README.md) · [Türkçe](README.md)

![TG200 Revision 4.2, cutaway](detail-design/turbogen2-cad/pictures-r4.2/report-stills/03-cutaway.jpg)

TG200 is a single-shaft turbogenerator that delivers 200 kW of electric power. A centrifugal compressor, a three-stage axial turbine and a direct-drive permanent-magnet alternator share one axis. The detail design adds fuel, oil, cooling, control, fire protection and air inlet systems to the core machine and gives the external equipment a new layout.

> This is a first-pass concept. **It has not been checked by a qualified engineer and is not for manufacture.** A hub burst is not contained, so the rotor parts are treated as critical parts.

## TG200 Revision 4.2

| Design data | Value |
|---|---:|
| DC output and voltage | 200 kW · 400 V |
| Rated speed | 45,000 rpm |
| Fuel flow, sea level ISA | 102.7 kg/h |
| Fuel flow, 20,000 ft ISA +20 °C | 77.0 kg/h |
| Dry mass from the bill of materials | 178.1 kg |
| Dry mass, design budget | 170.8 kg |
| Radiator and fans on the aircraft | 12.3 kg |
| Sensors | 77 |

Fuel flows are for a new engine with anti-ice off. With turbine efficiency 6 points lower, the sea level figure becomes 114.4 kg/h. The bill of materials is 7.3 kg above the budget, and 12 of its 222 lines have no mass yet.

**Changed in Revision 4.2**

- Overspeed protection is calculated at all 55 operating points. With one fast trip working, a parted shaft peaks at 112% speed.
- Turbine blades are directionally solidified MAR-M 247 LC. The blade containment ring is thicker (7 / 8 / 9 mm).
- 16 pilot nozzles and 16 air holes per row in both burner liners. This removes the excitation that met a blade vibration mode in the full-power range.
- The outer burner liner has film cooling, and its metal is estimated at 850 to 910 °C.
- The alternator bearings have designed flexible cages and oil film dampers. The core bearing cages were too stiff and have narrower bars.
- The impeller shroud has an abradable lining, and the 28 V battery is 250 Wh.

### Files

| Subject | Files |
|---|---|
| **Design report (Turkish)** | [PDF, 39 pages](detail-design/turbogen2-report-tr/TG200-tasarim-raporu-r4.2.pdf) · [Word](detail-design/turbogen2-report-tr/TG200-tasarim-raporu-r4.2.docx): detailed report on Revision 4.2, all results calculated |
| Core machine | [Geometry and materials](detail-design/turbogen2-design-r4.2/TG200-core-r4.2.json) · [Changes](detail-design/turbogen2-design-r4.2/changes-r4.2.json) · [Notes](detail-design/turbogen2-design-r4.2/README.md) |
| Systems and external layout | [Systems data](detail-design/turbogen2-design-r4.2/TG200-systems-r4.2.json) · [Revision 4 layout notes](detail-design/turbogen2-design-r4-externals/README.md) |
| Bill of materials | [Excel workbook](detail-design/turbogen2-bom-r4.2/TG200-BOM-R4.2.xlsx): 222 lines, materials, candidate vendors, open points |
| 3D model | [Model source and scripts](detail-design/turbogen2-cad/README.md) · [Pictures](detail-design/turbogen2-cad/pictures-r4.2/) |
| Videos (in Turkish) | [Walkthrough, 215 s](detail-design/turbogen2-cad/video/TG200-tanitim-r4.2-tr.mp4) · [Manufacturing and assembly, 224 s](detail-design/turbogen2-cad/video/TG200-imalat-montaj-r4.2-tr.mp4) · [Five-minute operation simulation, 340 s](detail-design/turbogen2-operation-r4.2/TG200-calistirma-r4.2-tr.mp4). Computer-generated narration, Turkish subtitle files beside the videos. In the operation video, loaded values come from the cycle model; start and idle values are estimates ([notes](detail-design/turbogen2-operation-r4.2/README.md)) |
| Design review | [Findings and open points](detail-design/turbogen2-review-r3/findings.md) · [Errors found in Revision 4.1](detail-design/turbogen2-report-review/findings.md) |
| Cycle solver | [Python package](detail-design/turbogen2-solver/README.md), compared with the archived MATLAB results |

![TG200 Revision 4.2, four views](detail-design/turbogen2-cad/pictures-r4.2/TG200-R4.2-complete-four-views.png)

### Main open points

- If the shaft parts, only the speed trip works and both fuel valves are slow, the speed reaches 122.3%. That is above the 120% disc design speed.
- Liner cooling and burner temperatures are hand estimates. Burner analysis and tests are needed.
- The effect of the diffuser vanes on surge margin is unknown until flow analysis and a compressor test are done.
- No ready-made part of suitable mass was found for the 13 bar fuel pump or the 28 V coolant pump.
- The external structure, pipes and deck have hand checks only. No finite element or vibration analysis has been run on them.
- Heat stress in the nozzle castings and turbine tip clearances are not calculated.
- Vendors are candidates from public sources. None has been contacted.

The review was done by a separate AI reviewer working independently of the designer. All 70 findings are closed, for this concept stage only.

### Status of the TG400

TG400 (400 kW · 800 V) is at [Revision 3](detail-design/turbogen2-design-r3-core/README.md). The new external layout and material changes have not been applied to it. Its design dry mass is 390.2 kg and its fuel flow at sea level ISA is 204.6 kg/h. [Systems data](detail-design/turbogen2-design-r3-systems/TG400-systems-r3.json)

---

# Preliminary design studies

Everything below describes the earlier theses and models that the detail design builds on. For TG200, current mass, size and material values are above.

## Volume II · Structural concept and preliminary sizing

**[Structural thesis · Revision D · 36 pages](structural/TurboGen2_Structural_Thesis.pdf)** · [Dimensioned A3 drawings for both machines](structural/TurboGen2_Structural_Drawings.pdf) · [Calculation files](structural/)

Volume II takes the operating points and wheel geometry from the aerodynamic study below and sizes the rotating train, cases, supports and permanent-magnet alternator installation. A comparison with small shaft engines and a bleed APU helps interpret the component mass budget. Appendix E (pp. 25–30) corrects the bore stresses and replaces the stationary frequency interpretation with a Campbell diagram, forward crossings, unbalance response and a torsional sensitivity study. Sustained excitation at the first TG200 crossing can exceed the cold gap in the assumed low-damping case. Appendix F (pp. 31–36) simulates startup and shutdown and compares 280 support choices. The [selected bearing targets](structural/bearing_selection.csv) retained positive modeled gaps in 144 adverse ramps. An additional 100 K shroud cooling sensitivity leaves as little as 26 µm on TG200 and 32 µm on TG400. See [station clearance bounds](structural/clearance_bounds.csv) and [reproduction instructions](structural/README.md). Measured support properties and thermal histories remain necessary.

| Concept | Estimated dry mass | Length × width × height | Sizing torque |
|---|---:|---:|---:|
| TG200 · 400 V | 120.4 kg | 1,095 × 474 × 694 mm | 197 N m |
| TG400 · 800 V | 293.5 kg | 1,549 × 670 × 981 mm | 558 N m |

The larger engine assembly exceeds its two-engine reference estimate by about 52 kg. The study retains the component estimate pending a redesign. Blade life, containment, rotor response and hot clearances require further validation. These are conceptual layouts.

## Matching two single-shaft turbogenerators across altitude

**[Read the illustrated engineering thesis · 28 pages](thesis/TurboGen2_Thesis.pdf)** · [Audit and source files](thesis/) · [Reproduce the simulation workflow](refined/TurboGen2_Tutorial.pdf)

A 200 kW turbogenerator needs nearly 444 kW of turbine power at 20,000 ft and ISA +20 °C. More than half drives the compressor. At sea level ISA the same compressor absorbs another 122 kW. This project asks how changing impeller and diffuser geometry affects fuel consumption when the generator has to keep supplying the same electrical load.

The thesis follows two geometrically related machines through five cycle revisions. TG200 supplies 200 kW at 400 V DC and TG400 supplies 400 kW at 800 V DC. Both use a titanium centrifugal impeller, a cooled three-stage Inconel turbine and a direct-drive permanent-magnet alternator. The study combines meanline calculations, electrical component models, T-MATS gas properties and native Simulink transients.

![Nine design actions from defining the electrical duty to selecting independent tests, with a return path to map development](thesis/design-flow.png)

### What the evidence supports

Both models matched their ratings at 105 static inlet conditions per machine. The refined compressor model predicts 1.13% lower fuel use at sea level ISA and 0.91% lower fuel use at the hot ceiling relative to the first compressor study. Restoring the earlier diffuser-loss coefficient reverses the saving at **18 of 105 conditions per size**. Figure 5.4 maps those points.

The two sizes share one geometry search. Their similar performance is a scaling check. The computed pressure peaks do not establish a physical surge line, and the mass estimates do not substantiate a hardware weight reduction. The thesis documents an internal simulated jury review and the changes it prompted.

### Thesis contents

| Pages | Chapter | Question |
|---|---|---|
| 2–5 | Abstract, notation and introduction | Why does the compressor dominate the shaft balance? |
| 6–8 | System architecture | How do gas flow, shaft work and DC demand close? |
| 9–12 | Turbomachinery | How do cooling, velocity triangles and diffuser loss enter the model? |
| 13–16 | Design decisions and iterations | Why three stages, 18° backsweep and a wider exit? |
| 17–22 | Results and numerical checks | Where do fuel savings reverse and how sensitive is the pressure peak? |
| 23–25 | Interpretation and conclusions | Which claims depend on new testing? |
| 26–28 | Appendices | What changed after review, and how can the calculations be checked? |

The thesis reanalyzes [simulation revision 6cf37ba](https://github.com/volkanaranengineering/TurboGen2/tree/6cf37ba5da073868027730330ca143f7479c5ab5). Start with the [paired fuel results](thesis/paired.csv), [iteration history](thesis/history.csv), [shaft balances](thesis/balance.csv) or [transient checks](thesis/runs.csv).

## Refined compressors and matched cycle · 16 December 2026

[Refinement results](refined/TurboGen2_Refinement.pdf) · [Design decisions](refined/TurboGen2_Decisions.pdf) · [Build tutorial](refined/TurboGen2_Tutorial.pdf) · [Reproduction and data](refined/README.md)

The refined TG200 and TG400 models match the previous cooled turbine maps with revised titanium impellers and vaneless diffusers. Use [TG200](refined/TG200/compressor.csv) and [TG400](refined/TG400/compressor.csv) for the current compressor maps. Calculated pressure peaks are model checks only. Physical surge validation requires independent measurements.

## Matched titanium compressors · 16 December 2026

[Compressor report](compressor/TurboGen2_Compressors.pdf) · [TG200 map](compressor/TG200/compressor.csv) · [TG400 map](compressor/TG400/compressor.csv) · [Rated comparisons](compressor/comparison.csv) · [Run instructions](compressor/README.md)

The matched models retain the cooled three-stage turbines. Fuel predictions differ by less than 0.30% across the rated grid. The auxiliary surge lookup exceeds its range at altitude. Surge margin remains unverified.

## Cooled three-stage turbines · 16 December 2026

[Aerodynamic report](aero/TurboGen2_Aerodynamics.pdf) · [TG200 map](aero/TG200/map.csv) · [TG400 map](aero/TG400/map.csv) · [Matched results](aero/comparison.csv) · [Run instructions](aero/README.md)

Both machines matched rated output at 105 steady points each. The projected sea-level fuel saving disappears with a six-point turbine efficiency penalty. The cooling and loss assumptions need experimental verification.

## Mechanical design review · 16 December 2026

[Read the mechanical report](mechanical/TurboGen2_Mechanical.pdf) · [Compare cutaways](mechanical/Cutaways.pdf) · [Component dimensions and masses](mechanical/components.csv) · [Reproduce calculations](mechanical/README.md)

The component-level rebuild **does not validate the earlier 7.1 / 12.4 kg weight credits**. The titanium compressor, Inconel 718 turbine and direct PMA study finds only 0.53 / 1.51 kg paired savings for the staged option, below practical design uncertainty. The original single radial wheel fails the nominal disc stress screen. The three-stage option requires new maps, cooling and rotor validation. The performance tables below document the earlier cycle study and its airflow-based weight proxy.

## Cycle optimization · 15 December 2026

[Read the comparison report](TurboGen2_Comparison.pdf) · [Design summary](design_comparison.csv) · [Steady comparison](steady_comparison.csv) · [Native transient results](dynamic_comparison.csv)

Performance study for two static-inlet single-shaft turbogenerators. Each selected design delivers its rated DC power at the 105 sampled conditions from 0 to 20,000 ft and ISA −20 to +20°C. Models use surrogate maps and scaled electrical components. No endurance, flight qualification or hardware validation is implied.

| Selected project | TG200 | TG400 |
|---|---:|---:|
| DC rating | 200 kW at 400 V | 400 kW at 800 V |
| Original → selected sea-level fuel, kg/h | 108.57 → 106.62 | 217.13 → 213.24 |
| Original → estimated dry mass, kg | 182.2 → 175.0 | 327.1 → 314.6 |
| Model | [TG200](final/TG200/TG200_Altitude.mdl) | [TG400](final/TG400/TG400_Altitude.mdl) |

Sea fuel is the equal-weight mean of the three full-load sea-level temperatures. The dry mass estimate uses the original core mass times the hot-ceiling airflow ratio to the power 0.8, plus the original electrical and integration allowances. The original net-power formula alone predicts no weight change. Use the original allowance until detailed mass estimates are available. Exhaust area increases 23.3%.

## Layout

- **final/TG200** and **final/TG400** are the selected, runnable projects. Each contains local Rev B MEX modules and source, final_design.mat, off-design trim files, native simulation.mat files, trajectory exports, checks, search grid and the 105-point envelope.
- **baseline** preserves the original study's parameters, sizing, trade and steady tables, scripts and reference trajectories. The baseline was compared using archived data.
- **TG200** and **TG400** at repository root document the first optimization pass. They contain search inputs and intermediate results. For a fresh first pass in a separate checkout, copy the corresponding final project's libraries, SimSetup, helper functions and model into these directories, keeping their four existing scripts. Use the final projects for ordinary simulation.
- **comparison.py** rebuilds the PDF and CSV comparisons from data exported for this study. It uses Python 3, ReportLab and Windows Calibri and Consolas fonts. Review the narrative and fixed labels before using it for different machines.

## Run in MATLAB

Use a clean MATLAB session for each project to avoid helper name collisions. Tested with Windows x64, MATLAB R2018b, Simulink and NASA T-MATS v1.3.3. Install T-MATS separately. Its Trunk directory must contain TMATS_Library and TMATS_Tools. Point TMATS_ROOT to that directory. The local Rev B sources retain NASA attribution and the Apache license. Build helpers are included for recompiling with a compatible MEX compiler.

From the repository root for TG200, or substitute 400 throughout for TG400, run the following.

```matlab
setenv('TMATS_ROOT','C:/path/to/T-MATS-master/Trunk')
cd final/TG200
open_system('TG200_Altitude')
```

Run starts a 10-second 100–90–100% load cycle at the hot ceiling. Close the model first to rerun exports. These calls replace generated evidence, so use a separate checkout for experiments.

```matlab
size_project(200)               % rerun refined selection
steady_project                  % fixed maps, solve and save trims
verify_envelope                 % 21 altitudes by 5 temperatures
for c = {'sea','seacold','seahot','cold','hot'}
    run_duty(200,c{1},.0025)
end
run_duty(200,'hot',.00125)
run_duty(200,'sea',.00125)
```

The batch scripts exit MATLAB. Use functions interactively. The dense check uses Newton iteration, and the overlapping 15 full-load points also use an independent simplex iteration with shared properties and maps.

## Decision and limitations

The normalized objective weights mean sea-level fuel 50%, estimated dry mass 35% and hot-ceiling fuel 15%. The refined search retains the original component efficiency assumptions and filters out higher hot-ceiling fuel, mass increases, nominal turbine rim speed above 697.8 m/s, design T4 above 1,290 K and exhaust area growth over 25%. Search rows with infinite scores were screened out. A geometry rejected before schedule evaluation appears only once.

The native model reaches 698.9 m/s simulated rim speed against a preliminary 700 m/s screen. The strict inlet check remains false at the hot ceiling and cold sea level, including the hot half-step repeats. Read the original checks.json files and page 6 of the report. Power caps are infinite and provide no mechanical acceptance. The next design review needs validated maps, exhaust losses, actual rotor and housing weights, cooling, electrical current margins and transient stress limits.
