# magnetic

## Magnetic Permeance

`Lib/Magnetic/Permeance`. Magnetic-domain analog of capacitance. Pins: 1=marked, 2=unmarked. Sign: flux Φ flows marked→unmarked.

Wrapped in pyplecs: no.

SPICE map: n/a (no SPICE equivalent).

<!-- BEGIN TABLE: magneticpermeance-parameters -->

| Name | Description |
| --- | --- |
| Permeance | Permeance of the path, in Wb/A (weber per ampere-turn). |
| Initial MMF | MMF at the start time, in A (ampere-turns). |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/magneticpermeance/_

<!-- END TABLE: magneticpermeance-parameters -->

<!-- BEGIN TABLE: magneticpermeance-probes -->

| Probe signal | Description |
| --- | --- |
| MMF | MMF, marked terminal minus unmarked terminal, in A (ampere-turns). |
| Flux | Flux through the block, in Wb. Positive when it enters at the marked terminal. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/magneticpermeance/_

<!-- END TABLE: magneticpermeance-probes -->

### Notes
- Permeance P = 1/Reluctance. Units Wb/A. Larger P = easier flux flow.
- Magnetic-domain dual: MMF↔V, flux-rate↔I, permeance↔C.

## Constant MMF

`Lib/Magnetic/Constant MMF`. Ideal magneto-motive-force source. Pins: 1=marked, 2=unmarked.

Wrapped in pyplecs: no.

SPICE map: n/a (no SPICE equivalent).

<!-- BEGIN TABLE: constantmmf-parameters -->

| Name | Description |
| --- | --- |
| Voltage | Source MMF, in A (ampere-turns). Default `1`. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/constantmmf/_

<!-- END TABLE: constantmmf-parameters -->

<!-- BEGIN TABLE: constantmmf-probes -->

| Probe signal | Description |
| --- | --- |
| MMF | Source MMF, in A (ampere-turns). |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/constantmmf/_

<!-- END TABLE: constantmmf-probes -->

### Notes
- Parameter labelled `Voltage` but unit is ampere-turns (analogy with electrical V source).
- Models permanent magnet or DC bias winding.

## Flux Rate Meter

`Lib/Magnetic/Flux Rate Meter`. Outputs dΦ/dt across two magnetic terminals. Pins: 1=p, 2=n, 3=signal out.

Wrapped in pyplecs: no.

SPICE map: n/a (no SPICE equivalent).

<!-- BEGIN TABLE: fluxratemeter-probes -->

| Probe signal | Description |
| --- | --- |
| Flux rate | `dΦ/dt` through the block, in Wb/s (= V). |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/fluxratemeter/_

<!-- END TABLE: fluxratemeter-probes -->

### Notes
- Output Wb/s = volts per turn. Multiply by N to get winding voltage.
- Loss-free. Inserts as zero-MMF branch.
