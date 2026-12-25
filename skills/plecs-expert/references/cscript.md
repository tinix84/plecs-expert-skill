# cscript

C-Script block. User-supplied C code runs at each major time step. Useful for custom logic, lookup tables, foreign-function calls. Pins: configurable input/output terminals.

Wrapped in pyplecs: no.

## Macro reference

The PLECS C-Script API exposes these macros to the user code. R = read-only, W = write-only, R/W = read-write.

<!-- BEGIN TABLE: c-scripts-table-0 -->

| Macro | Type | Access | Description |
| --- | --- | --- | --- |
| NumInputTerminals | int | R | Count of input terminals. |
| NumOutputTerminals | int | R | Count of output terminals. |
| NumInputSignals ( int i ) | int | R | Width (element count) of the signal at input terminal `i`. |
| NumOutputSignals ( int i ) | int | R | Width (element count) of the signal at output terminal `i`. |
| NumContStates | int | R | Count of continuous states. |
| NumDiscStates | int | R | Count of discrete states. |
| NumZCSignals | int | R | Count of zero-crossing signals. |
| NumParameters | int | R | Count of user parameters. |
| CurrentTime | double | R | Simulation time now. Inside the start function: start time of the simulation. |
| NumSampleTimes | int | R | Count of sample times. Older docs spell it `NumSampleTime`. If one name does not compile, use the other. |
| SampleTimePeriod ( int i ) | int | R | Period of sample time `i`. |
| SampleTimeOffset ( int i ) | int | R | Offset of sample time `i`. |
| IsMajorStep | int | R | `1` in a major time step, `0` in a minor one. |
| IsSampleHit ( int i ) | int | R | `1` when sample time `i` has a hit now, otherwise `0`. |
| NextSampleHit | double | R/W | Set this to the time of the next block execution. Works only with a registered discrete-variable sample time. |
| InputSignal ( int i , int j ) | double | R | Element `j` of input terminal `i`. More terminals than the default: set the count in the C-Script block. |
| OutputSignal ( int i , int j ) | double | R/W | Element `j` of output terminal `i`. Write it only in the output function. More terminals than the default: set the count in the C-Script block. |
| ContState ( int i ) | double | R/W | Continuous state `i`. Do not write it in minor time steps. |
| ContDeriv ( int i ) | double | R/W | Time derivative of continuous state `i`. |
| DiscState ( int i ) | double | R/W | Discrete state `i`. Do not write it in minor time steps. |
| ZCSignal ( int i ) | double | R/W | Zero-crossing signal `i`. |
| ParamNumDims ( int i ) | int | R | Count of dimensions of user parameter `i`. |
| ParamDim ( int i , int j ) | int | R | Size of dimension `j` of user parameter `i`. |
| ParamRealData ( int i , int j ) | double | R | Element `j` of user parameter `i`. `j` is a linear index: for arrays with more dimensions, compute it from `ParamNumDims` and `ParamDim`. On a string parameter: runtime error, or access violation when runtime checks are off. |
| ParamStringData ( int i ) | char* | R | Pointer to user parameter `i` as C string (UTF-8, null-terminated). On a parameter that is not a string: runtime error, or `NULL` when runtime checks are off. |
| WriteCustomStateDouble ( double val ) WriteCustomStateInt ( int val ) WriteCustomStateData ( void * data , int len ) | void void void | W | Saves one custom state: `double`, `int`, or `len` bytes of raw data. One call per value. |
| ReadCustomStateDouble () ReadCustomStateInt () ReadCustomStateData ( void * data , int len ) | double int void | R | Restores one custom state: `double`, `int`, or `len` bytes of raw data. One call per value. |
| SetErrorMessage ( char * msg ) | void | W | Reports an error from user code. PLECS stops after the present step. Put `return` directly after it. `msg` must be static memory. |
| SetWarningMessage ( char * msg ) | void | W | Reports a warning from user code. PLECS clears it when the present C-Script function returns, no manual reset. `msg` must be static memory. |

_Source: https://docs.plexim.com/plecs/latest/c-scripts/_

<!-- END TABLE: c-scripts-table-0 -->

### Notes
- `OutputSignal` writes are only valid inside the output function call. Other phases see them as read-only.
- `ContState` / `DiscState` cannot change during minor time steps. Update only in `update` function.
- `SetErrorMessage` aborts at end of step. Pair with `return` to skip the rest of the step.
- Error / warning string pointers must point to static memory. Don't pass stack buffers.
- For non-trivial logic prefer C-Script over masking-Lua: faster, debugger-friendly, type-checked.

## Field notes (PLECS 4.9, 2026-10-30)

- No `ParamNumElements` macro (compile error). Vector length: `ParamDim(i,0)*ParamDim(i,1)`, or pass `length(x)` as an extra parameter in the Parameters field and read it with `ParamRealData`.
- `M_PI` not defined in the C-Script compiler setup. Use the literal `3.141592653589793`.
- Number of inputs must be >= 1 ("Input width must be positive"). Source-type scripts: feed a `Constant` 0.
- Discrete controller copy of DSP firmware: sample time `1/(2*fsw)` for up-down carrier with sampling at zero and period; results used one sample later = put the "ISR" computation in the update function and the duty in the output function.
