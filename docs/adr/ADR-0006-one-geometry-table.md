# ADR-0006: Ship one geometry table, with a check for other PLECS versions

Date: 2026-12-25. Decided by the repository owner. Ticket: #16.

## Context

`geometry.json` was measured on PLECS 4.9. We compared this table with the wires in the Plexim demos of two versions. For each wire that starts at a measured block and has a corner point, we compared the first point with the terminal in the table.

| Demos | Wire ends | On the terminal line | Share |
|---|---|---|---|
| PLECS 4.7 | 2747 | 2742 | 99.8 % |
| PLECS 4.9 | 2514 | 2508 | 99.8 % |

Of the 89 demos that both versions have, 69 have the same coordinates.

Limits of this evidence:

- A wire end counts as correct if it has the same x or the same y as the terminal. This is a strong indication, but it is not a measurement of the symbol.
- One script made the comparison. The result is preliminary.
- PLECS 5.0 is not installed on the maintainer PC. We did not check it.

## Decision

1. Ship one table, measured on PLECS 4.9. The version stays in the field `plecs_version` of `geometry.json`.
2. The skill promises this: "Measured on 4.9. Checked against the 4.7 demos. Not checked on other versions."
3. Add the comparison as a small script. It takes a PLECS folder, compares the table with the demos in that folder, and names each block that differs.
4. Add a table for another version only if the check finds a difference.

## Reasons

- The evidence shows no difference between 4.7 and 4.9, so a second table has no content.
- The check needs no print, no PLECS start and no extra package. A user of PLECS 5.0 can run it.

## Alternatives not chosen

- One table for each version: this needs a manual print for each version, and each script must select a table.
- Each user calibrates: this needs PyMuPDF, a manual step and the maintainer scripts.

## Effect on the issues

| Issue | Effect |
|---|---|
| #7, #21 | They continue on PLECS 4.9 only. This decision does not depend on their result. New blocks go into the same table. |
| New issue | Write the check script (standard library only) and its test, and put the promise into `skills/plecs-layout/SKILL.md`. |
| #14 | The listing states the versions with the words of decision 2. |
