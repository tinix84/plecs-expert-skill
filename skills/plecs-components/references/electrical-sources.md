# electrical-sources

## AC Voltage Source

`Lib/Electrical/Sources/AC Voltage Source`. Sinusoidal voltage source. Pins: 1=p, 2=n. Sign: v = A·sin(ω·t + φ).

Wrapped in pyplecs: no.

SPICE map: `V<name> p n SIN(0 {A} {f} 0 0 {phi_deg})`.

<!-- BEGIN TABLE: acvoltagesource-parameters -->

| Name | Description |
| --- | --- |
| Amplitude | Peak value `A`, in V. Default `1`. |
| Frequency | Angular frequency `ω`, in rad/s. Default `2*pi*50` (= 50 Hz). |
| Phase | Phase angle `φ`, in rad. Default `0`. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/acvoltagesource/_

<!-- END TABLE: acvoltagesource-parameters -->

<!-- BEGIN TABLE: acvoltagesource-probes -->

| Probe signal | Description |
| --- | --- |
| Source voltage | Voltage of the source, in V. |
| Source current | Current through the source, in A. |
| Source power | Power that the source delivers at each instant, in W. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/acvoltagesource/_

<!-- END TABLE: acvoltagesource-probes -->

### Notes
- Frequency parameter is angular (rad/s), not Hz. Use `2*pi*f_hz` for Hz input.
- Default 2*pi*50 → 50 Hz mains.

## DC Voltage Source

`Lib/Electrical/Sources/DC Voltage Source`. Ideal constant voltage source. Pins: 1=p, 2=n.

Wrapped in pyplecs: no.

SPICE map: `V<name> p n {V}`.

<!-- BEGIN TABLE: dcvoltagesource-parameters -->

| Name | Description |
| --- | --- |
| Voltage | Constant output, in V. Default `1`. Scalar, or vector whose length sets the block width. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/dcvoltagesource/_

<!-- END TABLE: dcvoltagesource-parameters -->

<!-- BEGIN TABLE: dcvoltagesource-probes -->

| Probe signal | Description |
| --- | --- |
| Source voltage | Voltage of the source, in V. |
| Source current | Current through the source, in A. |
| Source power | Power that the source delivers at each instant, in W. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/dcvoltagesource/_

<!-- END TABLE: dcvoltagesource-probes -->

### Notes
- Vector form widens component into n parallel scalar sources.
- In `.plecs` file Type=`DCVoltageSource`, parameter Variable="V".

## Controlled Voltage Source

`Lib/Electrical/Sources/Controlled Voltage Source`. Voltage = signal input. Pins: 1=p, 2=n, 3=signal in.

Wrapped in pyplecs: no.

SPICE map: `B<name> p n V={signal}` (behavioral source).

<!-- BEGIN TABLE: controlledvoltagesource-parameters -->

| Name | Description |
| --- | --- |
| Discretization behavior | Hold applied to the control input once the model is discretized: zero-order or first-order. Third choice `Non-causal zero-order hold`: zero-order hold that takes the input of the present step, not of the step before. Compensates an input delay of known size. |
| Allow state-space inlining | Expert option, `on` / `off`. Default `off`. `on`: an input that is a linear sum of electrical measurements is removed as a variable; the state-space equations use the measured outputs in its place. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/controlledvoltagesource/_

<!-- END TABLE: controlledvoltagesource-parameters -->

<!-- BEGIN TABLE: controlledvoltagesource-probes -->

| Probe signal | Description |
| --- | --- |
| Source voltage | Voltage of the source, in V. |
| Source current | Current through the source, in A. |
| Source power | Power that the source delivers at each instant, in W. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/controlledvoltagesource/_

<!-- END TABLE: controlledvoltagesource-probes -->

### Notes
- Discretization sets ZOH vs FOH on input signal.
- State-space inlining = expert flag. Default off.

## Controlled Current Source

`Lib/Electrical/Sources/Controlled Current Source`. Current = signal input. Pins: 1=p, 2=n, 3=signal in. Sign: i flows p→n.

Wrapped in pyplecs: no.

SPICE map: `B<name> p n I={signal}` (behavioral source).

<!-- BEGIN TABLE: controlledcurrentsource-parameters -->

| Name | Description |
| --- | --- |
| Discretization behavior | Hold applied to the control input once the model is discretized: zero-order or first-order. Third choice `Non-causal zero-order hold`: zero-order hold that takes the input of the present step, not of the step before. Compensates an input delay of known size. |
| Allow state-space inlining | Expert option, `on` / `off`. Default `off`. `on`: an input that is a linear sum of electrical measurements is removed as a variable; the state-space equations use the measured outputs in its place. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/controlledcurrentsource/_

<!-- END TABLE: controlledcurrentsource-parameters -->

<!-- BEGIN TABLE: controlledcurrentsource-probes -->

| Probe signal | Description |
| --- | --- |
| Source current | Current of the source, in A. |
| Source voltage | Voltage between the source terminals, in V. |
| Source power | Power that the source delivers at each instant, in W. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/controlledcurrentsource/_

<!-- END TABLE: controlledcurrentsource-probes -->

### Notes
- Same discretization options as controlled voltage source.
- Probes report measured V across the source plus injected I.
