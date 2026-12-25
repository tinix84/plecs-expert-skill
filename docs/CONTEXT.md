# docs: records of why the skills are as they are

These files are dated records. They are not the current rules. The current drawing rules are in [conventions.md](../skills/plecs-layout/references/conventions.md), and the status of the work is in the GitHub issues.

| Question | Record |
|---|---|
| Which clients read which skill folder? | [client install paths](research/2026-09-28-client-install-paths.md) |
| What can we store from the PLECS manual and from other skills? | [licence boundary](research/2026-09-28-licence-boundary.md) |
| What do the Plexim demo sheets score, and which weights are wrong? | [score calibration](research/2026-09-28-score-calibration.md), with its script [score_calibration_demos.py](research/score_calibration_demos.py) |
| What did the layout code lack before the controller path? | [schematic layout research](research/2026-10-02-schematic-layout.md) |
| How does the controller placer decide position, wire or tag, and score? | [block-diagram layout design](superpowers/specs/2026-09-27-block-diagram-layout-design.md) |
| What are layout tasks L01 to L14, and which evidence closes each one? | [layout implementation plan](plans/2026-10-02-schematic-layout-implementation.md) |

The decisions for v1.0 are in `adr/`. Each record gives the reason and the effect on the issues.

| Decision | Record |
|---|---|
| Do the skills need `pyplecs`? | [ADR-0001](adr/ADR-0001-skills-are-self-contained.md) |
| Does v1.0 have an MCP server? | [ADR-0002](adr/ADR-0002-no-new-mcp-server-in-v1.md) |
| How are power stages drawn, and when is a drawing accepted? | [ADR-0003](adr/ADR-0003-power-stage-templates.md) |
| What does a long wire cost in the score? | [ADR-0004](adr/ADR-0004-long-wire-weight.md) |
| What happens to copied Plexim text and to the manual extractor? | [ADR-0005](adr/ADR-0005-plexim-text-and-manual-extractor.md) |
| Which PLECS versions does the geometry table cover? | [ADR-0006](adr/ADR-0006-one-geometry-table.md) |
| Which tests must pass before a release? | [ADR-0007](adr/ADR-0007-quality-gate-before-a-release.md) |
| What is in v1.0, how is it numbered, and where is it listed? | [ADR-0008](adr/ADR-0008-v1-release-criteria.md) |

The implementation plan is about 13,000 tokens. List its headings first, then read one section.

New research goes to `research/YYYY-MM-DD-<topic>.md`, with one new row in the first table. A new decision goes to `adr/ADR-NNNN-<topic>.md`, with one new row in the second table. If a decision changes, write a new record that replaces the old one.
