# electrical-passive

## Resistor

`Lib/Electrical/Passive Components/Resistor`. Linear ohmic dissipator. Pins: 1=p, 2=n. Sign: i flows p→n.

Wrapped in pyplecs: yes — `pyplecs.plecs_components.ResistorPlecsMdl`.

SPICE map: `R<name> p n {R}`.

<!-- BEGIN TABLE: resistor-parameters -->

| Name | Description |
| --- | --- |
| Resistance | R in Ω. Default `1`. Any sign allowed, also `0` and `inf`. Scalar: every element of a vectorized block gets this value. Vector `[R1 R2 ... Rn]`: one value per element, and n sets the block width. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/resistor/_

<!-- END TABLE: resistor-parameters -->

<!-- BEGIN TABLE: resistor-probes -->

| Probe signal | Description |
| --- | --- |
| Resistor voltage | `v_p - v_n`, in V. |
| Resistor current | Branch current, in A. Positive when it enters at the positive terminal. |
| Resistor power | Dissipated power, in W. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/resistor/_

<!-- END TABLE: resistor-probes -->

### Notes
- Vector form `[R_1 R_2 ... R_n]` builds n parallel scalar resistors with shared width.
- Power probe = `v_R * i_R`. Sign matches passive convention.

## Inductor

`Lib/Electrical/Passive Components/Inductor`. Stores magnetic energy. Pins: 1=p, 2=n. Sign: i_L flows p→n.

Wrapped in pyplecs: yes — `pyplecs.plecs_components.InductorPlecsMdl`.

SPICE map: `L<name> p n {L} IC={IL_init}`.

<!-- BEGIN TABLE: inductor-parameters -->

| Name | Description |
| --- | --- |
| Inductance | L in H. Default `0.001`. Finite values of either sign, also `0`. Three forms. Scalar: same L in every element. Vector `[L1 L2 ... Ln]`: uncoupled elements, `v_i = L_i * di_i/dt`, width n. Square n×n matrix: coupled elements, width n, `v = L * di/dt`, with self inductances `L_i` on the diagonal and mutual inductances `M_ij = M_ji = k_ij * sqrt(L_i * L_j)` off the diagonal. Matrix must be invertible. Ideal coupling makes it singular: use an inductor parallel to an Ideal Transformer for that case. |
| Initial current | `i_L` at the start time, in A. Default `0`. Scalar, or vector of block width. Arrow in the symbol = positive direction. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/inductor/_

<!-- END TABLE: inductor-parameters -->

<!-- BEGIN TABLE: inductor-probes -->

| Probe signal | Description |
| --- | --- |
| Inductor current | `i_L`, in A. Arrow in the symbol = positive direction. |
| Inductor voltage | `v_L` between the terminals, in V. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/inductor/_

<!-- END TABLE: inductor-probes -->

### Notes
- Initial current `IL_init` requires UIC in the `.tran` directive on SPICE side.
- Pin order matters for sign of `i_L` probe.
- Coupled inductors use a matrix `L`. Off-diagonal entries are mutual inductances `M_ij`.

## Capacitor

`Lib/Electrical/Passive Components/Capacitor`. Stores electric energy. Pins: 1=p (marked +), 2=n. Sign: v_C measured + over −.

Wrapped in pyplecs: yes — `pyplecs.plecs_components.CapacitorPlecsMdl`.

SPICE map: `C<name> p n {C} IC={V_init}`.

<!-- BEGIN TABLE: capacitor-parameters -->

| Name | Description |
| --- | --- |
| Capacitance | C in F. Default `100e-6`. Finite values of either sign, also `0`. Three forms. Scalar: same C in every element. Vector `[C1 C2 ... Cn]`: uncoupled elements, `i_i = C_i * dv_i/dt`, width n. Square n×n matrix: coupled elements, width n, `i = C * dv/dt`, with coupling terms `C_ij` off the diagonal. Matrix must be invertible (not singular). |
| Initial voltage | `v_C` at the start time, in V. Default `0`. Scalar, or vector of block width. “+” in the symbol = positive pole. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/capacitor/_

<!-- END TABLE: capacitor-parameters -->

<!-- BEGIN TABLE: capacitor-probes -->

| Probe signal | Description |
| --- | --- |
| Capacitor voltage | `v_C`, in V. Positive when the “+” terminal has the higher potential. |
| Capacitor current | `i_C`, in A. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/capacitor/_

<!-- END TABLE: capacitor-probes -->

### Notes
- Initial voltage `V_init` requires UIC in `.tran` on SPICE side.
- Coupled capacitors use a square matrix; matrix must be invertible.

## Transformer

`Lib/Electrical/Passive Components/Transformer`. Multi-winding magnetic coupling with finite magnetizing inductance. Pins: depend on `[w1 w2]`.

Wrapped in pyplecs: yes — `pyplecs.plecs_components.TransformerPlecsMdl`.

SPICE map: two coupled `L` lines plus `K<name> Lp Ls {coupling}`.

<!-- BEGIN TABLE: transformer-parameters -->

| Name | Description |
| --- | --- |
| Number of windings | `[w1 w2]`: count of primary windings `w1` and secondary windings `w2`. Default `[1 1]` = two windings, one on each side. |
| Number of turns | Row vector, one turns number per winding. Order: all primary windings, then all secondary windings. Length = `w1 + w2`. |
| Polarity | String of `+` and `-`, one character per winding. One single character sets all windings. |
| Magnetizing inductance | `L_m` seen from winding 1, in H. Scalar, not zero. |
| Initial magnetizing current | Current in `L_m` at the start time, in A. Scalar. Only `0` is valid when `L_m` is `inf`. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/transformer/_

<!-- END TABLE: transformer-parameters -->

### Notes
- Magnetizing inductance referred to first winding. Set inf for ideal transformer.
- Polarity vector controls dot orientation per winding.
- Initial magnetizing current must be 0 when L_m = inf.
