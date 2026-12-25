# ADR-0004: The score weight for a long wire is 5

Date: 2026-12-25. Decided by the repository owner. Ticket: #22.

## Context

The research applied the score weights to 346 signal-only sheets from the Plexim demos ([score calibration](../research/2026-09-28-score-calibration.md)).

- 21.0 % of the wires on these sheets are longer than 150 px.
- Two controller sheets score 130 and 145, mostly because of long wires. One lint error scores 100.
- The other weights showed no problem, or the study could not measure them.

## Decision

In `score.py`, change the weight `overlength_wires` from 10 to 5. Keep all other weights and the limit of 150 px.

## Reasons

Engineers draw long wires on purpose on wide controller sheets. A few long wires must not count more than a lint error.

## Limits

This decision does not change which sheets our placer accepts. The placer accepts a sheet only if its score is 0. The weight changes only how existing sheets compare with each other.

## Effect on the issues

No open execution issue contains this change. It needs a small new issue: change the weight in `score.py` and its test. The design record of 2026-09-27 keeps the old number, because it is a dated record.
