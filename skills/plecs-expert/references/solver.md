# solver

Solver settings live in the model's Simulation Parameters dialog. Override per run via the `SolverOpts` field; see [rpc-api.md](rpc-api.md). Wrapped via `pyplecs.PlecsServer.simulate` and `simulate_raw` — pass `solver_opts={'Solver': 'radau', ...}` etc.

## Simulation Time

Top-level run window. `StartTime` and `TimeSpan` are also exposed in `SolverOpts`.

<!-- BEGIN TABLE: simulation-parameters-simulation-time -->

| Name | Description |
| --- | --- |
| Start Time | Value of `t` at the start of the run, in s. No effect when the run starts from a stored system state: the time in that state applies. |
| Time Span | Length of the run. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-simulation-time -->

### Notes
- `StartTime` ignored when running from a stored system state.

## Solver — variable-step

Two variable-step methods: DOPRI (non-stiff, default) and RADAU (stiff). `auto` picks DOPRI then switches to RADAU on stiffness detection.

<!-- BEGIN TABLE: simulation-parameters-solver -->

| Name | Description |
| --- | --- |
| Variable-step | Step size follows the model: small in fast transients, large in slow phases, and adjusted to land on discontinuities. Best general choice. `DOPRI`: explicit Runge-Kutta, order 5 (Dormand-Prince). Best for non-stiff systems. Stops with advice to change solver when it finds stiffness (time constants several decades apart, which force tiny steps). `RADAU`: fully implicit Runge-Kutta, three stages, order 5 (Radau IIA). For stiff systems, slower than DOPRI on others. `auto`: starts with DOPRI and changes to RADAU when the system becomes stiff. The docs call both DOPRI and `auto` the default. `auto`: since PLECS 4.5. With PLECS Spice, more solvers are available. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-solver -->

## Solver — fixed-step

Fixed-step `discrete` solver. Used for real-time simulation and code-gen. Forward Euler for non-state-space dynamics.

<!-- BEGIN TABLE: simulation-parameters-solver-2 -->

| Name | Description |
| --- | --- |
| Fixed-step | Solver `Discrete`: time moves in equal steps, no solution of differential equations. Linear state-space part of the physical model is discretized. All other continuous states use Forward Euler. Events between two steps are handled with linear interpolation. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-solver-2 -->

## Variable-step solver options

Tuning knobs for DOPRI / RADAU. Defaults are usable; tighten `RelTol` and `AbsTol` if curves look noisy.

<!-- BEGIN TABLE: simulation-parameters-variable-step-solver-options -->

| Name | Description |
| --- | --- |
| Max Step Size | Upper limit for one step. Too small costs time. Reduce it if events get lost. For smooth curves, increase the refine factor instead. |
| Initial Step Size | Proposed size of step 1. Default `auto` = from the state derivatives at the start. Change it only if an event at the start gets lost. |
| Tolerances | Local error limit per state `i`: `err_i <= rtol * \|x_i\| + atol_i`. All states inside: next step is larger. One state outside: step is repeated with a smaller size. Default absolute tolerance `auto`: separate value for each state, from its largest magnitude so far. |
| Refine factor | Factor `r`: adds `r - 1` interpolated points (higher-order polynomial) to each accepted step. Smooth curves at much lower cost than a smaller maximum step. |
| Jacobian computation | Jacobian for stiff integration. `analytical` (default) = exact derivatives from the model, more accurate and faster. `finite differences` = older method, perturbs each state variable. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-variable-step-solver-options -->

### Notes
- `Refine factor` >1 cheaper than reducing `MaxStep` for smoother plots.
- `analytical` Jacobian preferred over `finite differences` for RADAU.

## Fixed-step options

<!-- BEGIN TABLE: simulation-parameters-fixed-step-solver-options -->

| Name | Description |
| --- | --- |
| Fixed step size | Step of the solver. Physical model is discretized with the same step. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-fixed-step-solver-options -->

## Circuit model — diode threshold

Globally controls turn-on detection for line-commutated devices.

<!-- BEGIN TABLE: simulation-parameters-circuit-model-options -->

| Name | Description |
| --- | --- |
| Diode Turn-On Threshold | Global turn-on threshold for line-commutated devices (diode, thyristor, GTO and similar). Default `0`. A diode turns on when its voltage exceeds forward voltage + threshold. The other devices use similar rules. `0` is fine for most models. A small positive value stops bouncing: open and close commands that alternate in successive steps, or inside one step. Typical source of bouncing: large stiff systems with many connected switches. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-circuit-model-options -->

## Circuit model — discretization and switch behavior

<!-- BEGIN TABLE: simulation-parameters-circuit-model-options-2 -->

| Name | Description |
| --- | --- |
| Non-ideal switch resistance (code generation) | Resistance of non-ideal switches in generated code. Since PLECS 4.9. |
| Disc. method | Discretization algorithm for the electro-magnetic state-space model. |
| ZC step size | Relative size of the step across a non-sampled event, for example a current or voltage zero crossing. Default `1e-9`. Used by the Switch Manager. |
| Tolerances | Limits for the consistency check of the states after a switching event. Defaults: relative `1e-3`, absolute `1e-6`. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-circuit-model-options-2 -->

## Sample times

<!-- BEGIN TABLE: simulation-parameters-sample-times -->

| Name | Description |
| --- | --- |
| Synchronize fixed-step sample times | On = PLECS looks for a common base sample rate for blocks with a discrete sample time. |
| Use single base sample rate | On = PLECS looks for one base rate for all blocks with a discrete sample time. Both options: free with a variable-step solver, on by default and locked with a fixed-step solver. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-sample-times -->

## State-space calculation

<!-- BEGIN TABLE: simulation-parameters-state-space-calculation -->

| Name | Description |
| --- | --- |
| Use extended precision | On = state-space matrices computed with higher precision. Use it when PLECS reports a system matrix close to singular. |
| Remove unused state-space outputs | On (default) = no output equations for meters that nothing uses. Turn it off if a script must extract the state-space matrices. Since PLECS 4.8, off by default in older models. |
| Enable state-space splitting | On = PLECS tries to divide the state-space model of a domain into independent parts, each computed and updated alone. Less work per step, good for real-time targets. |
| Display state-space splitting | On = diagnostic messages show which components form each part after the split. Helps to place the Model Settings blocks (electrical, rotational, translational). |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-state-space-calculation -->

## Data types

<!-- BEGIN TABLE: simulation-parameters-data-types -->

| Name | Description |
| --- | --- |
| Use floating-point data type for fixed-point signals | On = all fixed-point types become the floating-point type of the target. Since PLECS 4.8. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-data-types -->

## Assertions

<!-- BEGIN TABLE: simulation-parameters-assertions -->

| Name | Description |
| --- | --- |
| Assertion action | Global action for failed assertions. Default `use local settings` = action of each Assertion block. An assertion with local setting `ignore` stays ignored in all cases. Analyses and simulation scripts can disable part of the assertions. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-assertions -->

## Algebraic loops

<!-- BEGIN TABLE: simulation-parameters-algebraic-loops -->

| Name | Description |
| --- | --- |
| Method | Strategy of the nonlinear equation solver: line search or trust region. |
| Tolerance | Relative error limit. Iteration ends when both the largest relative change between two iterations and the largest relative residual of the loop equations are below it. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-algebraic-loops -->

## Diagnostics

Severity controls per failure mode. Default action: `error` for most.

<!-- BEGIN TABLE: simulation-parameters-diagnostics -->

| Name | Description |
| --- | --- |
| Division by zero | Action when a Product or Function block divides by zero: `ignore`, `warning` or `error`. Default in new models: `error`. Result is `±inf`, or `nan` for `0/0`, and can upset the blocks behind it. Older models: `warning` (default changed in PLECS 3.7). |
| Datatype overflow | Action on a data type overflow: error, warning or none. Without an error, the overflow setting of the block decides the result. Block setting `Assert with error` gives an error in all cases. Since PLECS 4.8. |
| Datatype inheritance conflict | Permits less strict rules for data type inheritance. Default in new models: `error`. Older models: `warning`. Since PLECS 4.8. |
| Continuous sample time conflict | Action on a continuous sample time conflict. Default in new models: `error`. Older models: `warning`. Since PLECS 4.8. |
| Negative switch loss | Action on a negative switching loss value: error, warning or none. Without an error, the thermal model gets `0` in place of the negative value. |
| Stiffness detection | DOPRI only. Warning or error when the model becomes stiff during the run, with advice to use RADAU. Reason: a non-stiff solver must keep its steps tiny on a stiff model to stay stable. |
| Max. number of consecutive zero-crossings | Variable-step solvers only. Highest count of steps in sequence that each contain a discontinuity (zero-crossing). Above it, PLECS stops with an error that names the components. Without the limit, step size can shrink until the run seems to hang. `0` = check off. |
| Algebraic loop with state machines | Action when an algebraic loop contains a State Machine: `ignore`, `warning` or `error`. Default `error`. Risk: loop iterations run the state machine several times in one step. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-diagnostics -->

## System State

<!-- BEGIN TABLE: simulation-parameters-system-state -->

| Name | Description |
| --- | --- |
| Block parameters | States start from the values in each block. |
| Stored system state | States start from a stored system state. Values in the blocks have no effect. Locked when no state is stored. |
| Store system state… | Button. Saves the last state of a transient run or an analysis, with time stamp and optional comment. Saving the model writes it into the model file for later sessions. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-system-state -->

## Diode Turn-On Threshold and Type (Blockset variant)

<!-- BEGIN TABLE: simulation-parameters-id1 -->

| Name | Description |
| --- | --- |
| Diode Turn-On Threshold | Global turn-on threshold for line-commutated devices (diode, thyristor, GTO and similar). Default `1e-3`. A diode turns on when its voltage exceeds forward voltage + threshold. The other devices use similar rules. `0` is fine for most models. A small positive value stops bouncing: open and close commands that alternate in successive steps, or inside one step. Typical source of bouncing: large stiff systems with many connected switches. Threshold is not the on-state drop: it only delays turn-on. Drop comes from the forward voltage and the on-resistance of the device. |
| Type | Method for the physical model equations. `Continuous state-space`: the Simulink solver integrates the states, and the Switch Manager uses Simulink zero-crossing detection for exact switching times. Variable-step solver only. Recommended solver: `ode45`, the Simulink default. Stiff circuits (for example large resistors in series with inductors) need a stiff Simulink solver. `Discrete state-space`: linear physical model runs in discretized form, other continuous states use Forward Euler. Works with variable-step and fixed-step solvers. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-id1 -->

## Discrete state-space options (Blockset)

<!-- BEGIN TABLE: simulation-parameters-discrete-state-space-options -->

| Name | Description |
| --- | --- |
| Sample time | Rate at which Simulink samples the circuit. `auto` or `-1` = inherited from the Simulink model. |
| Refine factor | Positive integer, default `1`. Internal step `Δt` = sample time / refine factor. Above 1: sample time can fit the digital controller while the circuit runs with a finer step. |
| Disc. method | Discretization algorithm for the electro-magnetic state-space model. |
| ZC step size | Relative size of the step across a non-sampled event, for example a current or voltage zero crossing. Default `1e-9`. Used by the Switch Manager. |
| Tolerances | Limits for the consistency check of the states after a switching event. Defaults: relative `1e-3`, absolute `1e-6`. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-discrete-state-space-options -->

## Diagnostics (Blockset variant)

<!-- BEGIN TABLE: simulation-parameters-id2 -->

| Name | Description |
| --- | --- |
| Zero crossing detection disabled | Severity (`warning` or `error`) of the message that PLECS gives when Simulink zero-crossing detection is off or set to “Adaptive”. PLECS needs exact zero crossings for its switching times. Many consecutive zero crossings: do not change the detection. Usual cause is low accuracy with a stiff model. Reduce the relative tolerance from `1e-3` (default) to `1e-5` or `1e-6`, replace `ode45` with a stiff solver (example: `ode23tb`), and set `Solver reset method` to `Robust` where available. |
| Number of consecutive gate signal changes | For a top-level Signal Inport set as gate signal. Such a signal must change at discrete instants only. More changes in consecutive steps than this count = error, sign of a faulty gate signal generator. `0` = check off. |
| Division by zero | Action when a Product or Function block divides by zero: `ignore`, `warning` or `error`. Default in new models: `error`. Result is `±inf`, or `nan` for `0/0`, and can upset the blocks behind it. Older models: `warning` (default changed in PLECS 3.7). |
| Datatype overflow | Action on a data type overflow: error, warning or none. Without an error, the overflow setting of the block decides the result. Block setting `Assert with error` gives an error in all cases. Since PLECS 4.8. |
| Datatype inheritance conflict | Permits less strict rules for data type inheritance. Default in new models: `error`. Older models: `warning`. Since PLECS 4.8. |
| Continuous sample time conflict | Action on a continuous sample time conflict. Default in new models: `error`. Older models: `warning`. Since PLECS 4.8. |
| Algebraic loop with state machines | Action when an algebraic loop contains a State Machine: `ignore`, `warning` or `error`. Default `error`. Risk: loop iterations run the state machine several times in one step. |
| Negative switch loss | Action on a negative switching loss value: error, warning or none. Without an error, the thermal model gets `0` in place of the negative value. |
| Assertion action | Global action for failed assertions. Default `use local settings` = action of each Assertion block. An assertion with local setting `ignore` stays ignored in all cases. Analyses and simulation scripts can disable part of the assertions. |
| Use floating-point data type for fixed-point signals | On = all fixed-point types become the floating-point type of the target. Since PLECS 4.8. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-id2 -->

## Sample times (Blockset variant)

<!-- BEGIN TABLE: simulation-parameters-id3 -->

| Name | Description |
| --- | --- |
| Synchronize fixed-step sample times | On = PLECS looks for a common base sample rate for blocks with a discrete sample time. |
| Use single base sample rate | On = PLECS looks for one base rate for all blocks with a discrete sample time. Both options: free in a Continuous State-Space model, on by default and locked in a Discrete State-Space model. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-id3 -->

## Algebraic loops (Blockset variant)

<!-- BEGIN TABLE: simulation-parameters-id4 -->

| Name | Description |
| --- | --- |
| Method | Strategy of the nonlinear equation solver: line search or trust region. |
| Tolerance | Relative error limit. Iteration ends when both the largest relative change between two iterations and the largest relative residual of the loop equations are below it. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-id4 -->

## State-space calculation (Blockset variant)

<!-- BEGIN TABLE: simulation-parameters-id5 -->

| Name | Description |
| --- | --- |
| Use extended precision | On = state-space matrices computed with higher precision. Use it when PLECS reports a system matrix close to singular. |
| Remove unused state-space outputs | On (default) = no output equations for meters that nothing uses. Turn it off if a script must extract the state-space matrices. Since PLECS 4.8, off by default in older models. |
| Enable state-space splitting | On = PLECS tries to divide the state-space model of a domain into independent parts, each computed and updated alone. Less work per step, good for real-time targets. |
| Display state-space splitting | On = diagnostic messages show which components form each part after the split. Helps to place the Model Settings blocks (electrical, rotational, translational). |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-id5 -->

## Simulink Coder integration (Blockset)

<!-- BEGIN TABLE: simulation-parameters-simulink-coder -->

| Name | Description |
| --- | --- |
| Target | Target for code from Simulink Coder. Choices: see [codegen.md](codegen.md). |
| Inline circuit parameters for RSim target | RSim target: parameter values inlined, or kept tunable. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/simulation-parameters/_

<!-- END TABLE: simulation-parameters-simulink-coder -->

### Notes
- "Blockset variant" tables (id1..id5) duplicate fields from PLECS Standalone with Simulink-specific names. Treat them as the same knobs.
- For pyplecs (Standalone XML-RPC) only the non-Blockset tables apply at run time.
