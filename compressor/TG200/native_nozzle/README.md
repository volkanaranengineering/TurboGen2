# Local inverse-property precision corrections (Revision B)

Sources copied from the installed NASA T-MATS v1.3.3 `Trunk/TMATS_Library/MEX` directory. Original author notices are retained. The installed library is unchanged.

Changes to upstream sources:

- `Nozzle_TMATS.c` is renamed `Nozzle_Benchmark.c`; its S-function name is changed accordingly.
- `sp2tc_TMATS.c`: internal entropy tolerance changes from 1e-4 to 1e-10, maximum iterations from 10 to 30.
- `benchmark_sp2t.c` is a new scalar MEX wrapper used only for independent inverse-property checks.

Revision B additionally links local `Compressor_RevB`, `Turbine_RevB` and
`Burner_RevB` S-functions to the same tighter entropy inverse and to a local
enthalpy inverse. `h2tc_TMATS.c` changes only the stopping tolerance from 1e-3
to 1e-10 BTU/lbm and the iteration ceiling from 11 to 30. Component body files,
NASA property tables, forward-property functions and interpolation routines
are unchanged. S-function source names are changed only for local isolation.
`revb_h2t.c` is a scalar validation/steady-cycle wrapper. No installed NASA
source or MEX file is overwritten.

`build_properties_revb` builds these local components and both property wrappers.
`test_properties_revb` checks 215 enthalpy and 860 entropy inversions against
independent scalar roots of the unchanged forward-property functions. This is
numerical verification of inverse routines, not experimental validation of
the gas properties or the engine. The corresponding Simulink library links are
disabled locally to select these S-functions; the model still uses NASA component
equations and its native iterative matching loop.

Build with `build_nozzle_benchmark`; test with `test_nozzle_precision`. The current environment uses MATLAB R2018b and MinGW64 6.3.0 at `C:/TDM-GCC-64`. MATLAB emits an unsupported-compiler-version warning, although compilation and the independent precision tests succeed. Rebuild and repeat the tests when changing MATLAB/compiler/platform; the included Windows MEX is not a portable binary.
