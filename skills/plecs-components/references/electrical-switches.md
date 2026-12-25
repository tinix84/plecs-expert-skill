# electrical-switches

## MOSFET

`Lib/Electrical/Power Semiconductors/MOSFET`. Externally controlled switch with on-resistance and optional thermal model. Pins: 1=drain, 2=source, 3=gate. Sign: i flows drain→source when on.

Wrapped in pyplecs: yes — `pyplecs.plecs_components.MosfetWithDiodePlecsMdl`.

SPICE map: n/a (ideal-switch model). Closest analog: `M<name> d g s body NMOS` plus parallel body diode.

<!-- BEGIN TABLE: mosfet-parameters -->

| Name | Description |
| --- | --- |
| On-resistance | `R_on` in the on-state, in Ω. Default `0`. |
| Initial conductivity | State at the start time. Zero = blocking, any other value = conducting. |
| Thermal description | Data for switching loss, conduction loss and thermal equivalent circuit. Empty: loss follows from the drop `v_on = R_on * i`. |
| Thermal interface resistance | `R_th` of the layer between case and heat sink, in K/W. Default `0`. Since PLECS 4.6. |
| Number of parallel devices | Number `N_p` of equal devices in parallel. Default `1`. Circuit equations keep one switch element. Parameters (thermal description, `R_th`, `R_on`) describe one device. Losses and other probes give the total of all devices. Each device carries `1/N_p` of the current, total loss = `N_p` × loss of one device, effective `R_on` and `R_th` = value / `N_p`. `N_p > 1` excludes vectorization: scalar parameters and scalar connections only. PLECS example model: “Thermal Modeling with Parallel Devices”. Since PLECS 5.0. |
| Initial temperature | Junction temperature at the start time. Needs a device with internal thermal impedance. A thermal DC analysis sets the other thermal capacitances. Blank: all of them start from the external temperature. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/mosfet/_

<!-- END TABLE: mosfet-parameters -->

<!-- BEGIN TABLE: mosfet-probes -->

| Probe signal | Description |
| --- | --- |
| MOSFET voltage | `v` from drain to source. |
| MOSFET current | `i` from drain to source. |
| MOSFET gate signal | Gate input of the MOSFET. |
| MOSFET conductivity | Internal switch state: `0` = blocking, `1` = conducting. |
| MOSFET junction temperature | Temperature of thermal capacitor 1 in the equivalent Cauer network. |
| MOSFET conduction loss | Conduction loss, continuous signal, in W. Needs placement on a heat sink. |
| MOSFET switching loss | Switching loss, energy pulse per event, in J. Needs placement on a heat sink. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/mosfet/_

<!-- END TABLE: mosfet-probes -->

### Notes
- pyplecs wrapper covers MOSFET with body diode model.
- Loss probes (conduction, switching, junction temp) require placement on a Heat Sink.
- In `.plecs` files Type=`Mosfet`. Parameters: `Ron`, `s_init`, `thermal`, `Rth`, `T_init`.

## IGBT

`Lib/Electrical/Power Semiconductors/IGBT`. Externally controlled switch with forward-voltage drop and on-resistance. Pins: 1=collector, 2=emitter, 3=gate. Sign: i flows C→E when on.

Wrapped in pyplecs: no.

SPICE map: n/a (ideal-switch model).

<!-- BEGIN TABLE: igbt-parameters -->

| Name | Description |
| --- | --- |
| Forward voltage | `V_f`: constant collector-emitter voltage added in the on-state, in V. Default `0`. |
| On-resistance | `R_on` in the on-state, in Ω. Default `0`. |
| Initial conductivity | State at the start time. Zero = blocking, any other value = conducting. |
| Thermal description | Data for switching loss, conduction loss and thermal equivalent circuit. Empty: loss follows from the drop `v_on = V_f + R_on * i`. |
| Thermal interface resistance | `R_th` of the layer between case and heat sink, in K/W. Default `0`. Since PLECS 4.6. |
| Initial temperature | Junction temperature at the start time. Needs a device with internal thermal impedance. A thermal DC analysis sets the other thermal capacitances. Blank: all of them start from the external temperature. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/igbt/_

<!-- END TABLE: igbt-parameters -->

<!-- BEGIN TABLE: igbt-probes -->

| Probe signal | Description |
| --- | --- |
| IGBT voltage | `v` from collector to emitter. |
| IGBT current | `i` from collector to emitter. |
| IGBT gate signal | Gate input of the IGBT. |
| IGBT conductivity | Internal switch state: `0` = blocking, `1` = conducting. |
| IGBT junction temperature | Temperature of thermal capacitor 1 in the equivalent Cauer network. |
| IGBT conduction loss | Conduction loss, continuous signal, in W. Needs placement on a heat sink. |
| IGBT switching loss | Switching loss, energy pulse per event, in J. Needs placement on a heat sink. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/igbt/_

<!-- END TABLE: igbt-probes -->

### Notes
- IGBT on-state drop = `V_f + R_on * i`. MOSFET drop = `R_on * i` only.
- No body diode by default — pair with `IGBT with Diode` block when free-wheel needed.

## Diode

`Lib/Electrical/Power Semiconductors/Diode`. Self-commutated rectifier. Pins: 1=anode, 2=cathode. Sign: i flows A→K when forward-biased.

Wrapped in pyplecs: no.

SPICE map: `D<name> p n DMOD`.

<!-- BEGIN TABLE: diode-parameters -->

| Name | Description |
| --- | --- |
| Forward voltage | `V_f`: constant anode-cathode voltage added in the on-state, in V. Default `0`. |
| On-resistance | `R_on` in the on-state, in Ω. Default `0`. |
| Thermal description | Data for switching loss, conduction loss and thermal equivalent circuit. Empty: loss follows from the drop `v_on = V_f + R_on * i`. |
| Thermal interface resistance | `R_th` of the layer between case and heat sink, in K/W. Default `0`. Since PLECS 4.6. |
| Number of parallel devices | Number `N_p` of equal devices in parallel. Default `1`. Circuit equations keep one switch element. Parameters (thermal description, `R_th`, `R_on`) describe one device. Losses and other probes give the total of all devices. Each device carries `1/N_p` of the current, total loss = `N_p` × loss of one device, effective `R_on` and `R_th` = value / `N_p`. `N_p > 1` excludes vectorization: scalar parameters and scalar connections only. PLECS example model: “Thermal Modeling with Parallel Devices”. Since PLECS 5.0. |
| Initial temperature | Junction temperature at the start time. Needs a device with internal thermal impedance. A thermal DC analysis sets the other thermal capacitances. Blank: all of them start from the external temperature. |
| Switch model (CPU code generation) | Switch model that the generated code uses. |
| Fundamental grid frequency | Frequency at which open non-ideal switches get a higher series impedance, in Hz. Default `0`. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/diode/_

<!-- END TABLE: diode-parameters -->

<!-- BEGIN TABLE: diode-probes -->

| Probe signal | Description |
| --- | --- |
| Diode voltage | `v` from anode to cathode. |
| Diode current | `i` from anode to cathode. |
| Diode conductivity | Internal switch state: `0` = blocking, `1` = conducting. |
| Diode junction temperature | Temperature of thermal capacitor 1 in the equivalent Cauer network. |
| Diode conduction loss | Conduction loss, continuous signal, in W. Needs placement on a heat sink. |
| Diode switching loss | Switching loss, energy pulse per event, in J. Needs placement on a heat sink. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/diode/_

<!-- END TABLE: diode-probes -->

### Notes
- Self-commutated. Turn-on threshold set globally via `TurnOnThreshold` solver param.
- In `.plecs` Type=`Diode`. Parameters: `Vf`, `Ron`, `thermal`, `Rth`, `T_init`.

## Switch (ideal)

`Lib/Electrical/Switches/Switch`. Externally controlled ideal short/open. Pins: 1=p, 2=n, 3=control.

Wrapped in pyplecs: no.

SPICE map: n/a (ideal-switch model).

<!-- BEGIN TABLE: switch-parameters -->

| Name | Description |
| --- | --- |
| Initial conductivity | State at the start time. Default `0`. Zero = open, any other value = closed. Scalar, or vector of the implicit block width. |
| Switch model (CPU code generation) | Switch model that the generated code uses. |
| Fundamental grid frequency | Frequency at which open non-ideal switches get a higher series impedance, in Hz. Default `0`. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/switch/_

<!-- END TABLE: switch-parameters -->

<!-- BEGIN TABLE: switch-probes -->

| Probe signal | Description |
| --- | --- |
| Switch conductivity | Switch state: `0` = open, `1` = closed. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/switch/_

<!-- END TABLE: switch-probes -->

### Notes
- Lossless. No `Ron`, no `Vf`. Use MOSFET/IGBT for non-ideal modeling.
- Control input >0 closes the switch.
