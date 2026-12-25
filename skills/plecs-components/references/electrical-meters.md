# electrical-meters

## Voltmeter

`Lib/Electrical/Meters/Voltmeter`. Reads voltage between two electrical nodes. Pins: 1=p, 2=n, 3=signal out. Sign: V_out = V_p − V_n.

Wrapped in pyplecs: no.

SPICE map: n/a (PLECS-specific instrumentation).

<!-- BEGIN TABLE: voltmeter-probes -->

| Probe signal | Description |
| --- | --- |
| Measured voltage | Meter reading, in V. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/voltmeter/_

<!-- END TABLE: voltmeter-probes -->

### Notes
- No parameters. Outputs control-domain signal.
- Use a wire from the signal port to a Scope or controller block.

## Ammeter

`Lib/Electrical/Meters/Ammeter`. Reads current through a series branch. Pins: 1=p, 2=n, 3=signal out. Sign: I_out flows p→n.

Wrapped in pyplecs: no.

SPICE map: n/a (PLECS-specific instrumentation).

<!-- BEGIN TABLE: ammeter-probes -->

| Probe signal | Description |
| --- | --- |
| Measured current | Meter reading, in A. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/ammeter/_

<!-- END TABLE: ammeter-probes -->

### Notes
- Inserts in series. Acts as a zero-impedance branch.
- For loss-free measurement use ammeter, not a small resistor.

## Scope

`Lib/System/Scope`. Multi-channel time-series viewer. Pins: 1..N=signal in.

Wrapped in pyplecs: no (data extraction goes through PlecsProbe + datastream RPC).

SPICE map: n/a (PLECS-specific instrumentation).

<!-- BEGIN TABLE: scope-scope-setup -->

| Name | Description |
| --- | --- |
| Number of plots | Count of plots in the window. One input terminal and one settings tab per plot. |
| Sample time | Sampling of the inputs, in s. Period, or `[period offset]`. Default `-1` = inherited. `0` = continuous. Otherwise a valid discrete fixed-step pair. |
| Limit samples | On: scope keeps only the newest n samples, which caps memory in long runs. Off: scope keeps all samples. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/scope/_

<!-- END TABLE: scope-scope-setup -->

<!-- BEGIN TABLE: scope-time-axis-parameters -->

| Name | Description |
| --- | --- |
| Display time axis | Place of the time axis: below every plot, or below the bottom plot only. |
| Time axis label | Text below the time axis. |
| Time range | Width of the time window at the start, in s. `auto` = full simulation time range. |
| Scrolling mode | What happens when the time passes the right edge. `paged`: plots clear and the axis jumps by one full window, so the old right edge becomes the left edge. `continuous`: curves move left all the time and new data appears at the right edge. Continuous mode redraws large areas often and can slow the simulation. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/scope/_

<!-- END TABLE: scope-time-axis-parameters -->

<!-- BEGIN TABLE: scope-individual-plot-parameters -->

| Name | Description |
| --- | --- |
| Title | Heading above the plot. |
| Axis label | Text left of the y-axis. |
| Y-limits | Lower and upper y limit at the start. `auto` = fit to the minimum and maximum of the curves in view. `Keep baseline` = the automatic range always contains the given baseline value. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/scope/_

<!-- END TABLE: scope-individual-plot-parameters -->

### Notes
- Sample time -1 = inherit. 0 = continuous. Pair of [Tp Toff] = discrete.
- Limit samples option drops oldest data once cap is hit. Use in long sims.
- For programmatic readout, route signals to Output ports and use `simulate` RPC.
