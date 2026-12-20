# TurboGen2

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

## Latest matched designs · 16 December 2026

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
