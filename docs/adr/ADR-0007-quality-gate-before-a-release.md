# ADR-0007: Measure the skills on five tasks before each release

Date: 2026-12-25. Decided by the repository owner. Ticket: #24.

## Context

- Phase 1 used one task, the rectifier, with three runs with the skills and three without. Nobody repeated the test after the block-diagram placer was added.
- The maintainer has no API key. The runs occur as subagents in a session, not in CI.
- The [agentskills.io guide](https://agentskills.io/skill-creation/evaluating-skills) (read 2026-12-25) recommends runs with and without the skill, and automatic checks.

## Decision

**Tasks.** There is one task for each job:

1. Draw a power stage.
2. Draw a controller sheet.
3. Tidy an existing model without a change to the circuit.
4. Write a C-Script.
5. Run a parameter sweep through XML-RPC.

**Runs.** Claude does each task three times with the skills and three times without them (30 runs). Codex does each task one time with the skills (5 runs). Gemini is not tested, and the README says so.

**Checks.** A script checks each run. The checks are: the model loads, it simulates, the result is within the tolerance, lint has 0 errors, and the connections are correct. Tasks 4 and 5 use only the checks that apply to them. A run passes if all its checks pass.

**Gate.** A release tag is permitted when all these conditions hold for the Claude runs:

1. Each task passes in at least 2 of 3 runs with the skills.
2. The total with the skills is higher than the total without them.
3. The total with the skills is not lower than at the last release.

The Codex runs are recorded. They are not part of the gate.

**Record.** The results go into `docs/research/YYYY-MM-DD-skill-evaluation-<version>.md`. The record names the model, the PLECS version and the commit.

## Reasons

- One task cannot measure six skills. The C-Script skill and the testing skill need their own tasks.
- Agents make random errors. The limit of 2 of 3 accepts one bad run, but it stops a weak task.

## Alternatives not chosen

- Three layout tasks only: two new skills are then released without a measurement.
- Three agents with 30 runs each: the cost for each release is too high.
- All 15 runs must pass: one random error stops the release.
- Record the numbers without a limit: this does not stop a bad release.

## Effect on the issues

| Issue | Effect |
|---|---|
| New issue | Write the five task texts, the input models and the check script in `tests/evals/`. Use only models that we made. PLECS must run for the checks. |
| #8, #9, #10 | Each issue supplies the content that its task measures. |
| #13 | The Codex runs are the proof of the Codex install path. |
| #14 | The tag needs a passed gate. |
