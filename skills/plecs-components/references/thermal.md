# thermal

## Heat Sink

`Lib/Thermal/Heat Sink`. Frame element. Encloses semiconductors so loss probes can inject heat into a thermal network. Pins: variable thermal terminals (configurable).

Wrapped in pyplecs: no.

SPICE map: n/a (no SPICE equivalent).

<!-- BEGIN TABLE: heatsink-parameters -->

| Name | Description |
| --- | --- |
| Number of terminals | Count of external thermal terminals. Default `0`. |
| Thermal capacitance | Internal heat capacity, in J/K. Default `0`. With `0`, the heat sink needs an external thermal capacitance or a fixed temperature. |
| Initial temperature | Heat sink temperature minus thermal reference at the start time, in °C. Blank or `nan`: PLECS finds the value with a thermal DC analysis. |
| Width | Width of the internal capacitance and of the external terminals. Default `1`. Above 1, all enclosed components need the same width. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/heatsink/_

<!-- END TABLE: heatsink-parameters -->

<!-- BEGIN TABLE: heatsink-probes -->

| Probe signal | Description |
| --- | --- |
| Temperature | Heat sink temperature minus thermal reference, in °C. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/heatsink/_

<!-- END TABLE: heatsink-probes -->

### Notes
- Heat sink is a graphical frame. Drag around devices to enclose them.
- Capacitance 0 → must connect external thermal cap or ambient temperature.
- Width must match enclosed device width when vectorized.

## Thermal Capacitor

`Lib/Thermal/Thermal Capacitor`. Stores heat. Thermal-domain analog of electrical capacitor. Pins: 1=p (marked +), 2=n.

Wrapped in pyplecs: no.

SPICE map: n/a (no SPICE equivalent).

<!-- BEGIN TABLE: thermalcapacitor-parameters -->

| Name | Description |
| --- | --- |
| Capacitance | Heat capacity, in J/K. Default `1`. Finite values of either sign, also `0`. |
| Initial temperature | Temperature difference at the start time, in °C: port to port, or port to thermal reference. Blank or `nan`: PLECS finds the value with a thermal DC analysis. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/thermalcapacitor/_

<!-- END TABLE: thermalcapacitor-parameters -->

<!-- BEGIN TABLE: thermalcapacitor-probes -->

| Probe signal | Description |
| --- | --- |
| Temperature | Temperature across the capacitance, in °C. Positive when the “+” terminal is hotter than the unmarked terminal. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/thermalcapacitor/_

<!-- END TABLE: thermalcapacitor-probes -->

### Notes
- Units J/K. Sign convention: + terminal is hotter side.
- Pair with thermal resistor blocks to build Foster/Cauer networks.

## Ambient Temperature

`Lib/Thermal/Ambient Temperature`. Fixed-temperature thermal source. Pins: 1=thermal terminal, 2=signal in (when external).

Wrapped in pyplecs: no.

SPICE map: n/a (no SPICE equivalent).

<!-- BEGIN TABLE: ambienttemperature-parameters -->

| Name | Description |
| --- | --- |
| Allow vector connection to scalar heat sink | Matters only when the inner connection is a vector. `off` (default): a scalar heat sink is also accepted, and all elements join its single node. `on`: the heat sink must be a vector of the same width. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/ambienttemperature/_

<!-- END TABLE: ambienttemperature-parameters -->

### Notes
- Thermal-domain analog of an electrical voltage source.
- Default: scalar heat sink absorbs all elements of vector inner connection.
