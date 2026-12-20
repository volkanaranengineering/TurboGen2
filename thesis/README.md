# Cilt I · Çevrim ve aerodinamik tasarım

[İngilizce özgün tez](TurboGen2_Thesis.pdf) · [İki cilt için Türkçe kılavuz](../README.md) · [Cilt II Türkçe](../structural/TurboGen2_Structural_Thesis_TR.pdf) · [Birleşik PDF](../TurboGen2_Cilt_I_II.pdf)

Bu cilt, iki türbogeneratörün çevrim eşleştirmesini, kompresör çarkı ve difüzör seçimini, türbin soğutmasını ve elektrik yükü değişimlerini inceler. Sayfa 3’teki içindekiler bağlantılarıyla bölümlere geçebilirsiniz. İkinci ciltte aynı çalışma noktalarından mekanik yükler elde edilir.

# Reviewed engineering thesis

[Open the thesis](TurboGen2_Thesis.pdf) and use the linked contents on page 3. Appendix A records the simulated jury questions and revisions. This edition has no external examiner or institutional endorsement.

## Reproduce the audit

The inputs are the original simulation files from commit 6cf37ba5da073868027730330ca143f7479c5ab5. The scripts use the surrounding repository. To reproduce later with a changed model, place this thesis folder inside a clean copy of that input revision. No MATLAB run is needed for the manuscript audit.

Use Python 3.12 on Windows with Calibri, Consolas, Georgia and ReportLab. From this directory run

```powershell
python -m pip install reportlab
python audit.py
python make.py
pdftoppm -png -singlefile -f 4 -l 4 -r 180 -x 102 -y 825 -W 1320 -H 674 TurboGen2_Thesis.pdf design-flow
```

The final command uses Poppler and refreshes the README figure. The manuscript includes fixed interpretation and tables for the archived design. Review them before using a different input revision.

## Evidence tables

- [history.csv](history.csv) aligns five revisions by electrical load, altitude and offset. The sea mean averages −20, 0 and +20 °C at full load.
- [paired.csv](paired.csv) joins previous, refined and fixed-loss fuel rates in kg/h. Saving and retained are percentages relative to the preceding compressor at equal load. Negative retained values identify reversals. Stress denotes a steeper low-flow loss assumption, unrelated to material stress.
- [balance.csv](balance.csv) recomputes auxiliary drag from the reference coefficients. The residual in watts is turbine output minus compressor, generator shaft and auxiliary power.
- [runs.csv](runs.csv) collects native time-history checks. The minimum and stress fields contain modeled margins in percent. The atm flag is zero for the six inlet discrepancies discussed in Appendix B.

Raw solver outputs remain in the original project directories. See [the simulation tutorial](../refined/TurboGen2_Tutorial.pdf) for the separate MATLAB and T-MATS workflow.
