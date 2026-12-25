# control

Note: pyplecs wraps the Turn-On Delay control block as `pyplecs.plecs_components.TurnOnDelayPlecsMdl`. Other control blocks below have no pyplecs wrapper — set parameters via `PlecsServer.set_value` and route signals through Output ports.

## Continuous PID Controller

`Lib/Control/Continuous/Continuous PID Controller`. P / I / PI / PD / PID controller in continuous time with anti-windup. Pins: 1=ref/error in, 2=control out, optional reset/initial-condition/saturation aux ports.

Wrapped in pyplecs: no.

<!-- BEGIN TABLE: continuouspidcontroller-anti-windup-methods -->

| Name | Description |
| --- | --- |
| Back-Calculation | Feeds the difference between saturated and unsaturated output back into the integrator. Output above the upper limit: integral term goes down. Output below the lower limit: integral term goes up. Gain `K_bc` sets how fast the integrator resets, so the quality of the anti-windup depends on it. Usual choice for full PID: `K_bc = sqrt(K_i / K_d)`. For PI (`K_d = 0`): `K_bc = K_i / K_p`. |
| Conditional Integration | Freezes the integrator while the output is saturated and `e` and `u` have equal signs. Integration goes on when it moves the output back into the linear range. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/continuouspidcontroller/_

<!-- END TABLE: continuouspidcontroller-anti-windup-methods -->

<!-- BEGIN TABLE: continuouspidcontroller-anti-windup-methods-2 -->

| Name | Description |
| --- | --- |
| Anti-Windup with External Saturation | Applies when `Saturation` = `external`. Both methods still work. With an `Anti-windup method` other than `none`, the block shows an extra port `u*`: connect the output of the external Saturation block there. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/continuouspidcontroller/_

<!-- END TABLE: continuouspidcontroller-anti-windup-methods-2 -->

<!-- BEGIN TABLE: continuouspidcontroller-basic -->

| Name | Description |
| --- | --- |
| Controller type | One of `P`, `I`, `PI`, `PD`, `PID`. |
| Parameter source | Origin of the gains: `internal` = mask parameters, `external` = input signals. |
| Proportional gain Kp | Gain of the P term. Visible when `Parameter source` = `internal` and type is `P`, `PI`, `PD` or `PID`. |
| Integral gain Ki | Gain of the I term. Visible when `Parameter source` = `internal` and type is `I`, `PI` or `PID`. |
| Derivative gain Kd | Gain of the D term. Visible when `Parameter source` = `internal` and type is `PD` or `PID`. |
| Derivative filter coefficient Kf | Sets the pole of the first-order filter on the D term. Visible when `Parameter source` = `internal` and type is `PD` or `PID`. |
| External reset | Event that resets the integrator (I term only). `rising`: signal goes from 0 to a positive value. `falling`: from a positive value to 0. `either`: both edges. `level`: output stays at the initial value as long as the reset input is not 0. |
| Initial condition source | Origin of the integrator start value: `internal` = parameter `Initial condition`, `external` = input signal. |
| Initial condition | Start value of the integrator. Scalar, or vector of the implicit block width. Visible when `Initial condition source` = `internal`. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/continuouspidcontroller/_

<!-- END TABLE: continuouspidcontroller-basic -->

<!-- BEGIN TABLE: continuouspidcontroller-anti-windup -->

| Name | Description |
| --- | --- |
| Saturation | `internal` = limiter inside the block. `external` = limiter that the user adds outside the block; the inner one is then off. |
| Saturation limits | Origin of the limits: `constant` = mask parameters, `variable` = input signals. |
| Upper saturation limit | Highest output value. `inf` = no limit. Vectorized signals: vector with one element per input signal. Visible when `Saturation` = `internal` and `Saturation limits` = `constant`. |
| Lower saturation limit | Lowest output value. `-inf` = no limit. Vectorized signals: vector with one element per input signal. Visible when `Saturation` = `internal` and `Saturation limits` = `constant`. |
| Anti-Windup method | Protection of the integrator against windup. Methods: see the table above. |
| Back-calculation gain | `K_bc`. Visible when `Anti-windup method` = `Back-calculation`. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/continuouspidcontroller/_

<!-- END TABLE: continuouspidcontroller-anti-windup -->

<!-- BEGIN TABLE: continuouspidcontroller-probes -->

| Probe signal | Description |
| --- | --- |
| Proportional action | P part of the output. |
| Integral action | I part of the output. |
| Derivative action | D part of the output. |
| Controller output before saturation | Limiter input. |
| Controller output after saturation | Limiter output. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/continuouspidcontroller/_

<!-- END TABLE: continuouspidcontroller-probes -->

### Notes
- Anti-windup options: none, back-calculation, conditional. Pick back-calc for full PID; conditional integration for PI without `K_bc`.
- External saturation gives access to a `u*` feedback port for proper anti-windup.
- Reset edge selectable: rising, falling, either, level.

## Transfer Function

`Lib/Control/Continuous/Transfer Function`. Continuous-time LTI block in `s`. Pins: 1=in, 2=out.

Wrapped in pyplecs: no.

<!-- BEGIN TABLE: transferfcn-parameters -->

| Name | Description |
| --- | --- |
| Numerator coefficients | Vector `[n_n ... n_1 n_0]`, highest power of `s` first. Example: `s^3+2s` → `[1,0,2,0]`. Matrix = one input with several outputs, one row per output. |
| Denominator coefficients | Vector `[d_n ... d_1 d_0]`, highest power of `s` first. Order must be at least the numerator order. |
| Initial condition | Start values `[x_n ... x_1 x_0]` of the states in controller normal form. Count of states = highest power of `s` in the denominator. Second-order form: `Y/U = b2*(a2 + (a1*s + a0)/(s^2 + b1*s + b0))`. General coefficients: `b_n = 1/d_n`, `a_n = n_n`, and for `i < n`: `b_i = d_i/d_n`, `a_i = n_i - n_n*d_i/d_n`. Normalized case (`n_n = 0`, `d_n = 1`): `b_i = d_i`, `a_i = n_i`. Scalar = same value for all states. Several inputs (scalar expansion): matrix, one row per input. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/transferfcn/_

<!-- END TABLE: transferfcn-parameters -->

<!-- BEGIN TABLE: transferfcn-probes -->

| Probe signal | Description |
| --- | --- |
| Input | Block input. |
| Output | Block output. |
| State | States of the controller normal form. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/transferfcn/_

<!-- END TABLE: transferfcn-probes -->

### Notes
- Coefficients descending order of `s`. Pad zeros for missing terms (e.g. `s^3 + 2s` → `[1 0 2 0]`).
- Denominator order ≥ numerator order. Required for proper transfer function.
- Multi-output via matrix numerator: row per output.

## State Machine

`Lib/Control/State Machine`. Discrete event-driven FSM with C-code transition logic.

Wrapped in pyplecs: no.

<!-- BEGIN TABLE: statemachines-table-0 -->

| Macro | Type | Access | Description |
| --- | --- | --- | --- |
| CurrentTime | double | R | Simulation time now. |
| SetErrorMessage ( char * msg ) | void | W | Reports an error from user code. PLECS stops after the present step. Put `return` directly after it. `msg` must be static memory. |
| SetWarningMessage ( char * msg ) | void | W | Reports a warning from user code. PLECS clears it after each step, no manual reset. `msg` must be static memory. |

_Source: https://docs.plexim.com/plecs/latest/statemachines/_

<!-- END TABLE: statemachines-table-0 -->

<!-- BEGIN TABLE: statemachines-table-1 -->

| Type | Value |  |
| --- | --- | --- |
| Continuous | [0, 0] or 0 |  |
| Discrete-Periodic | [ T p , T o ] or T p | `T_p` = period, `0 < T_p`. `T_o` = offset, `0 <= T_o < T_p`. |
| Inherited | [-1, 0] or -1 |  |

_Source: https://docs.plexim.com/plecs/latest/statemachines/_

<!-- END TABLE: statemachines-table-1 -->

### Notes
- Sample-time conventions same as elsewhere in PLECS: -1 inherit, 0 continuous, [Tp Toff] discrete.
- `SetErrorMessage` aborts after the current step. Pair with a `return` statement.
