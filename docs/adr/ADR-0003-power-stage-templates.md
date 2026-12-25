# ADR-0003: Power stages use four templates in v1.0, and no optimiser

Date: 2026-12-25. Decided by the repository owner. Ticket: #17.

## Context

- The rectifier example gives row, column and direction hints to the automatic placer. It has 0 lint findings and correct connections, and it simulates (mean DC voltage 553.5 V). The bridge legs still have long loops, and the source wires make detours (#8).
- The router draws those wires. Hints fix the positions of the parts, but not the wires.
- A six-pulse bridge, a half-bridge leg, an H-bridge and a three-phase inverter are the same drawing: N vertical legs between two rails.
- `score.py` measures controller sheets. It gives the rectifier 560 points. On all Plexim demo sheets, 24.9 % of the wires are longer than its limit of 150 px ([score calibration](../research/2026-09-28-score-calibration.md)).

## Decision

**Content.** Version 1.0 has four templates:

| Template | Parameters |
|---|---|
| `source_rl` | 1 or 3 phases, with series R and L |
| `bridge` | number of legs, and device: diode, MOSFET or IGBT |
| `dc_link` | capacitor, load and voltmeter between the rails |
| `boost_cell` | inductor, switch and diode |

A boost PFC is `bridge`, `boost_cell` and `dc_link` in a row. The optimiser is not in v1.0.

**Join.** A template adds its parts at fixed relative positions, and it draws its inner wires on straight lines. It gives named ports, for example `a`, `b`, `c`, `dcp`, `dcn` and `gate_1`. Neighbouring templates align on the rails and join with straight wires. The router draws only the wires between a template and other parts.

**Acceptance.** A template is accepted when all these conditions hold:

1. Lint has 0 errors, and the connections equal the netlist.
2. The inner wires of the template have no bend, and no wire between templates crosses another wire.
3. The simulation result agrees with the stored value.
4. The owner approves one PLECS screenshot of the template, one time.

After the approval, a test compares the coordinates. A new screenshot is necessary only if the coordinates change.

## Reasons

- Fixed inner wires remove the cause of the detours. Hints do not.
- Templates fix the positions, so an optimiser has little to improve. It also needs a power-stage score, which does not exist.
- The rectifier shows that automatic checks can pass on a drawing that is not finished. One approval by a person closes that gap.

## Alternatives not chosen

- Three templates without `boost_cell`: buck, boost and PFC sheets stay with the automatic placer.
- Hints only: the detours stay.
- One PLECS Subsystem for each template: this hides the circuit, and Subsystem geometry works in one orientation only.
- A power-stage score with a target of 0: this is the first half of the optimiser work.

## Effect on the issues

| Issue | Effect |
|---|---|
| #8 | The scope becomes the four templates, the join by ports and the four conditions. Remove the optimiser and the condition "scores 0". Rebuild `example_rectifier.py` from `source_rl`, `bridge` and `dc_link`, and add one boost PFC example. The owner must approve the screenshots, so an agent cannot close #8 alone. |
| #7 | `ThreePhaseMeter` does not block a template. The templates use single ammeters. |
