# Impeller and diffuser refinement

[Results](TurboGen2_Refinement.pdf) · [Decision history](TurboGen2_Decisions.pdf) · [Tutorial](TurboGen2_Tutorial.pdf)

This directory is the current matched design. The prior reference is ../compressor. The turbine map files are unchanged. All numerical results are preliminary.

## Rebuild

Start from a clean working copy. Python 3.12, NumPy, ReportLab, pypdf, Windows fonts, MATLAB R2018b, Simulink and the T-MATS 1.3.3 Trunk directory are used. See the tutorial for the complete earlier pipeline. The archived stages remain inputs to the following commands.

1. In refined run `python build.py`, `python prepare.py` and `python fixed.py`.
2. In each TG folder use fresh MATLAB sessions with TMATS_ROOT set. Run `matched_batch` then `fixed_batch`. Both exit MATLAB. The second script requires the nominal final_design.mat. Keep the nominal Simulink run and sensitivity separate. To inspect the latest model use load_design before opening TG200_Refined.mdl or TG400_Refined.mdl.
3. In refined run `python audit.py`, `python duties.py`, `python report.py`, `python guides.py` and `python verify.py`. Narrative and checks describe this configuration. Review them when changing a design.

## Data

- candidates.csv ranks all 576 dimensionally similar designs. Widths and diameters are TG200 mm. Scale by √2 for TG400. Angles are degrees.
- compressor.csv stores SI reference-state speed lines. map.csv contains the cooled turbine. fixed_loss.csv retains compressor geometry with the earlier loss coefficient.
- envelope.csv and fixed_results.csv are the rated matches. comparison.csv joins both sizes with previous results. duty.csv covers native time histories. A zero atm flag means the strict inlet tolerance was exceeded. Hardware power caps were not imposed.
- peaks.csv and peak_sensitivity.csv are numerical maxima, independently checked for the nominal case by crosscheck.csv. margins.csv in each duty folder uses actual corrected inlet flow. The built-in auxiliary SPR lookup includes a numerical extrapolation beyond peak flow. Do not use it or proxy_margin_pct for stability decisions.
- No independent rig line was supplied. To compare with test data use rig_template.csv and rig_check.py as described in the tutorial. The model cannot certify surge margin. Shock indicators use ideal local normal shocks and are separate from cycle losses.
