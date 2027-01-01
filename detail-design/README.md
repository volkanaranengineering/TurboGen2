# Detail design: TG200 Design Revision 4.2

Current state of the detail design that follows the studies in the rest of this repository. First-pass concept, **not checked by a qualified engineer and not for manufacture**.

| Folder | Content | Applies to |
|---|---|---|
| [`turbogen2-design-r4.2/`](turbogen2-design-r4.2/) | Core machine and systems: geometry, materials, protection, burner cooling, bearing supports, scripts | TG200, current |
| [`turbogen2-design-r4.1-core/`](turbogen2-design-r4.1-core/) | Revision 4.1 core data | Input of the 4.2 scripts |
| [`turbogen2-design-r4-externals/`](turbogen2-design-r4-externals/) | Revision 4 systems and layout outside the engine, brackets, pipes, looms | Input of the 4.2 scripts; layout notes still apply |
| [`turbogen2-bom-r4.2/`](turbogen2-bom-r4.2/) | Bill of materials workbook with candidate vendors | TG200, current |
| [`turbogen2-cad/`](turbogen2-cad/) | 3D model source, pictures, videos | TG200 at 4.2, TG400 at 3 |
| [`turbogen2-operation-r4.2/`](turbogen2-operation-r4.2/README.md) | Five-minute operation video in Turkish, its data and scripts | TG200, current |
| [`turbogen2-review-r3/`](turbogen2-review-r3/findings.md) | Review findings and open points | Revisions 3 to 4.2 |
| [`turbogen2-report-review/`](turbogen2-report-review/findings.md) | Design errors found in Revision 4.1, corrected in 4.2 | TG200 |
| [`turbogen2-design-r3-core/`](turbogen2-design-r3-core/), [`turbogen2-design-r3-systems/`](turbogen2-design-r3-systems/) | Revision 3 data and calculation scripts | TG400 current; basis for TG200 4.2 |
| [`turbogen2-report-tr/`](turbogen2-report-tr/) | Detailed design report in Turkish, PDF and Word | TG200, current |
| [`turbogen2-solver/`](turbogen2-solver/) | Python cycle solver, checked against the MATLAB results | Both |

The review was done by a separate AI reviewer working independently of the designer. "Closed" in the findings means closed for this concept stage.

Keep the folder names: the scripts find each other by them. Python 3.10 or later with numpy and scipy covers most scripts. Structural scripts also need `gmsh` and `scikit-fem`, plots need `matplotlib`, the workbook needs `openpyxl`. Export scripts overwrite the data files in place, so run them on a copy.

    cd turbogen2-solver && python -m unittest
    cd turbogen2-design-r4.2/scripts && python checks_r4_2.py
    cd turbogen2-bom-r4.2/scripts && python bom.py
