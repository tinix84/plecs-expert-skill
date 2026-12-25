# rpc-api

PLECS exposes an XML-RPC interface on `localhost:1080` (default). pyplecs wraps a curated subset via `pyplecs.PlecsServer`. Methods on that wrapper: `close`, `health_check`, `is_available`, `load_modelvars`, `run_sim_with_datastream`, `run_sim_with_mat_file`, `set_value`, `simulate`, `simulate_batch`, `simulate_raw`. Anything else use `plecs_rpc(...)` for live introspection.

## Scope export — bitmap options

Field bag passed to `plecs.scope.SaveAsImage` and similar. Not wrapped — call via `plecs_rpc('plecs.scope.SaveAsImage', ...)`.

<!-- BEGIN TABLE: scripting-table-0 -->

| Name | Description |
| --- | --- |
| Size | Bitmap `[width height]` in pixels. Integers. |
| Resolution | Pixels per inch. Integer. |
| TimeRange | Time range of the exported data. Two reals. |
| XLim | x-axis limits. Two reals. Same as `TimeRange` for a normal scope. |
| YLim | y-axis limits. Cell array, two reals per plot. One plot: plain vector is enough. |
| XLabel | Label of the x-axis. String. |
| YLabel | Labels of the y-axes. Cell array, one string per plot. One plot: plain string is enough. |
| Title | Plot titles. Cell array, one string per plot. One plot: plain string is enough. |
| LegendPosition | `none`, `topleft`, `topmiddle`, `topright`, `bottomleft`, `bottommiddle` or `bottomright`. |
| Font | Font name for labels and legend. String. |
| LabelFontSize | Font size of the labels, in points. Integer. |
| LegendFontSize | Font size of the legend, in points. Integer. |

_Source: https://docs.plexim.com/plecs/latest/scripting/_

<!-- END TABLE: scripting-table-0 -->

## SolverOpts — simulate / simulate_raw

`SolverOpts` overrides solver settings for one simulation run. Wrapped via `pyplecs.PlecsServer.simulate` and `simulate_raw` — pass dict as `solver_opts=` kwarg.

<!-- BEGIN TABLE: scripting-table-1 -->

| Parameter | Description |
| --- | --- |
| Solver | `auto`, `dopri`, `radau` or `discrete`. With a PLECS Spice license also `sdirk` and `esdirk`. |
| StartTime | Value of the time `t` at the start of the run, in s. |
| TimeSpan | Length of the run, in s. Run ends when `t` has advanced by this amount. |
| StopTime | Obsolete. Exists only for old scripts. Do not use it in new code: set `TimeSpan`. |
| OutputTimes OutputTimesOption | Select the time points in the result. Modes: see the OutputTimesOption table. `OutputTimes`: since PLECS 4.5. `OutputTimesOption`: since PLECS 4.7. |
| InitialSystemState | State at the start of the run. Replaces the System State setting of the model. Source: `plecs('get', mdlName, 'SystemState')` after a simulation or a steady-state analysis. Since PLECS 4.7. |
| Timeout | Limit on wall-clock time, in s. Not negative. `0` = no limit. PLECS stops the run with a timeout error at the limit. Since PLECS 4.1. |
| MaxStep | See [solver.md](solver.md), Max Step Size. Variable-step solvers only. |
| InitStep | See [solver.md](solver.md), Initial Step Size. Variable-step solvers only. |
| FixedStep | Step of the fixed-step solver. Physical model is discretized with the same step. Fixed-step solver only. |
| AbsTol | See [solver.md](solver.md), Tolerances (absolute). |
| RelTol | See [solver.md](solver.md), Tolerances (relative). |
| Refine | See [solver.md](solver.md), Refine factor. |

_Source: https://docs.plexim.com/plecs/latest/scripting/_

<!-- END TABLE: scripting-table-1 -->

## SolverOpts — SPICE simulation

More `SolverOpts` fields, for models with SPICE circuits (PLECS Spice). From the PLECS 5.0 manual, which names no start version. Meaning and dialog names: [SPICE solver options](https://docs.plexim.com/plecs/latest/spice/using-spice/#section-spice-solver-options).

<!-- BEGIN TABLE: scripting-table-2 -->

| Parameter | Description |
| --- | --- |
| MixedSignalSolverBypassOperatingPoint | `on` / `off`. `on` = no operating point analysis, simulation starts from zero. |
| MixedSignalSolverInitialConditions | `on` / `off`. Decides if the operating point analysis uses the initial conditions from the user. |
| MixedSignalSolverMaxNewtonIterations | Limit on Newton iterations in each implicit stage. Transient analysis. |
| MixedSignalSolverNumThreads | Limit on solver threads in a SPICE simulation. |
| OperatingPointMaxNewtonIterations | Limit on Newton iterations. Operating point analysis. |
| OperatingPointRelativeNewtonTolerance | Relative tolerance of the local integration error. Operating point analysis. |
| OperatingPointAbsoluteNewtonTolerance | Absolute tolerance of the local integration error. Operating point analysis. |
| OperatingPointNodalVoltageNewtonTolerance | Tolerance of the node voltages. Operating point analysis. |
| SpiceTemperature | Default temperature of SPICE circuits. Same as netlist directive `.temp`. |
| SpiceShuntGMin | Small conductance from each node to ground. Avoids ill-conditioned matrices. |
| SpiceInductorRPar | Ratio that sets a resistance parallel to each inductor. |
| SpiceInductorRSer | Small resistance in series with each inductor. |
| SpiceCapacitorGPar | Ratio that sets a conductance parallel to each capacitor. |

_Source: https://docs.plexim.com/plecs/latest/scripting/_

<!-- END TABLE: scripting-table-2 -->

## OutputTimesOption — output-time mode

Controls how `OutputTimes` is interpreted by the scripted simulator. Use via `solver_opts={'OutputTimes': [...], 'OutputTimesOption': 'specified'}`.

<!-- BEGIN TABLE: scripting-table-3 -->

| OutputTimesOption | Interpretation of OutputTimes |
| --- | --- |
| specified | Only the points in `OutputTimes`. Default when `OutputTimes` is present and `OutputTimesOption` is not. |
| additional | All solver steps, plus the points in `OutputTimes`. |
| range | All solver steps from `OutputTimes(1)` to `OutputTimes(end)`. With more than two values, the values between are in the result too. |

_Source: https://docs.plexim.com/plecs/latest/scripting/_

<!-- END TABLE: scripting-table-3 -->

## AnalysisOpts — steady-state and small-signal

Field bag for `plecs.analyze(...)`. Not wrapped — call via `plecs_rpc('plecs.analyze', mdl, name, opts)`.

<!-- BEGIN TABLE: scripting-table-4 -->

| Parameter | Description |
| --- | --- |
| TimeSpan | Period of the system = least common multiple of the periods of its independent sources. |
| StartTime | Start time of the simulation. |
| Tolerance | Relative error limit for convergence of the steady-state analysis. |
| MaxIter | Highest count of iterations in a steady-state analysis. |
| JacobianPerturbation | Relative change of the state variables for the approximation of the Jacobian. |
| JacobianCalculation | Method for the Jacobian: `full` or `fast`. Default `fast`. |
| InitCycles | Count of plain simulation cycles before the analysis. Gives the steady-state search a better start point. |
| ShowCycles | Count of steady-state cycles to simulate after the analysis. Steady-state analysis only. |
| FrequencyRange | Lowest and highest perturbation frequency. Small-signal analysis only. |
| FrequencyScale | Spacing of the sweep frequencies: linear or logarithmic. Small-signal analysis only. |
| AdditionalFreqs | Vector of extra frequencies on top of the automatic ones. Small-signal analysis only. |
| NumPoints | Count of automatic frequencies. Small-signal analysis only. |
| Perturbation | Block path of the active Small Signal Perturbation block. Full path, without the model name. Small-signal analysis only. |
| Response | Block path of the Small Signal Response block, which records the system response. Full path, without the model name. Small-signal analysis only. |
| AmplitudeRange | Range of the sine amplitude. AC sweep only. |
| Amplitude | Height of the discrete pulse. Impulse response analysis only. |
| MaxNumberOfThreads | Limit on parallel threads. |
| ShowResults | Bode plot after the analysis, yes or no. Small-signal analysis only. Since PLECS 4.3. |

_Source: https://docs.plexim.com/plecs/latest/scripting/_

<!-- END TABLE: scripting-table-4 -->

## OutputFormat / ModelVars / SolverOpts — top-level options struct

Top-level dict given to `plecs.simulate(mdl, opts)` or `plecs.analyze(mdl, name, opts)`. `ModelVars` is wrapped via `pyplecs.PlecsServer.load_modelvars` (loads a `.m` file) and via `set_value` (per-parameter). `SolverOpts` is wrapped via `simulate` / `simulate_raw`. `OutputFormat` controls return shape; pyplecs wrappers select the right value.

<!-- BEGIN TABLE: scripting-scripted-simulation-and-analysis-options -->

| Name | Description |
| --- | --- |
| OutputFormat | Optional string. `Plain` (default) = RPC struct. `MatFile` = binary MAT-file, more efficient for results with many points, but the client must be able to read it. Since PLECS 4.4. |
| ModelVars | Optional struct, field name = variable name. Replaces values from the model initialization commands. Types: scalar, vector, matrix, 3d array, string. Order: initialization commands, then `ModelVars`, then component parameters. |
| SolverOpts | Optional struct, field name = solver parameter. Replaces values from the Simulation Parameters dialog. Fields: the two SolverOpts tables above. |

_Source: https://docs.plexim.com/plecs/latest/scripting/_

<!-- END TABLE: scripting-scripted-simulation-and-analysis-options -->

<!-- BEGIN TABLE: scripting-scripted-simulation-and-analysis-options-2 -->

| Name | Description |
| --- | --- |
| AnalysisOpts | Optional struct for an analysis, field name = analysis parameter. Replaces values from the Analysis Tools dialog. Fields: AnalysisOpts table above. |

_Source: https://docs.plexim.com/plecs/latest/scripting/_

<!-- END TABLE: scripting-scripted-simulation-and-analysis-options-2 -->

### Notes
- pyplecs targets the simulation path. Steady-state and small-signal analysis are not wrapped — call via `plecs_rpc('plecs.analyze', mdl, name, opts)`.
- `MatFile` mode returns binary; `simulate_raw` covers it. `Plain` returns dict; `simulate` covers it.
- Variable overrides via `ModelVars` apply after init commands and before component param evaluation.

## Field notes: getting usable results out of `plecs.simulate` (PLECS 4.9, 2026-10-30)

- `OutputTimes` must sit inside `SolverOpts`: `plecs.simulate(name, {ModelVars: {...}, SolverOpts: {OutputTimes: [...]}})`. As a top-level key it is silently ignored and every solver step comes back (hundreds of MB of XML for 0.4 s of a switched model).
- All `OutputTimes` must lie in `[StartTime, TimeSpan]`; build them as `t0 + k*dt`, clamp the last one (accumulating `t += dt` overshoots).
- `ModelVars` accepts vectors (XML-RPC arrays), e.g. a measured input profile of 200k samples. Model reads it in a C-Script via `ParamRealData`.
- Fault string for a C-Script compile error only says "Error(s) during compilation in component ..."; no compiler message. Bisect: temp copies of the model with code variants, load + simulate each.
- Output grid vs switching (fixed-grid results of a switched model):
  - Coarse grid (e.g. 5 us at 80 kHz) aliases the switching ripple into the baseband.
  - Grid that is a fraction of Tsw (Tsw/20) locks to the carrier: averages of chopped currents jump whenever a switching edge passes a sample instant.
  - Chopped quantities (switch / DC-side currents) are worst: one sample flips by the full current. Use >= 50 samples per Tsw, or a grid that is not a fraction of Tsw, or average per switching period inside the model.
  - Comparing with an old export: same input profile, same time instants, same filter. The old export carries the same artefact with an unknown carrier phase; compare on a fine grid (e.g. 8 sub-phases per original sample) before calling a difference real.
- Visual check of a loaded model: capture the model window with Win32 `PrintWindow` (repository helper `maintainer/shot_window.ps1`). `plecs.load` opens the window in PLECS Standalone.
