# ADR-0008: Content, version number and listing of v1.0

Date: 2026-12-25. Decided by the repository owner. Ticket: #25.

## Context

- The repository has four skills, no tag and no CHANGELOG. CI runs on Ubuntu and Windows with Python 3.10 and 3.12.
- Only `.claude-plugin/plugin.json` has a version. The number is 0.1.0, and it never changed. Claude Code does not update an installed plugin while this number stays the same ([publish a plugin](https://code.claude.com/docs/en/plugins/publish), read 2026-12-25).
- The Agent Skills specification has no version field.
- The same Claude Code page sends submissions for the Anthropic directory to `claude.ai/directory/manage`. A submission needs a paid plan and a pass of the strict plugin validation.
- The [client showcase](https://agentskills.io/clients) of agentskills.io describes itself as a list of agent products. We found no way to list a skill repository there.

## Decision

**Content.** Version 1.0 needs all these items:

1. Six skills: the four present skills, `plecs-cscript` (#9) and `plecs-testing` (#10).
2. The four power-stage templates with approved screenshots (#8, ADR-0003).
3. The Plexim descriptions rewritten (ADR-0005).
4. The geometry check and the version promise (ADR-0006).
5. Verified install paths (#13), and the old skill copy removed from `pyplecs` (#6, ADR-0001).
6. The README section about the simulation server of `pyplecs` (#12, ADR-0002).
7. One PLECS screenshot of the controller example, approved by the owner.
8. CI passes on Ubuntu and Windows, and the integration tests pass with PLECS open.
9. The quality gate passes (ADR-0007).

These items come after v1.0: the manual extractor (#11), the optimiser, and blocks that stay unmeasured (#7).

**Version.** The repository has one version number. The number in `plugin.json`, the git tag and the entry in `CHANGELOG.md` are equal. A skill has no version of its own. A change to `skills/` reaches plugin users only with a new number.

**Listing.** After the tag `v1.0.0`, submit the plugin to the Anthropic directory, and add a link to the README of `pyplecs`. Do not make a PyPI package or an agentskills.io entry. The owner makes the submission, because it uses the account of the owner.

## Reasons

- The skills refer to each other, and the gate tests them together. One number is sufficient.
- The skill folders already contain the scripts. A PyPI package is a second release channel for the same files.

## Alternatives not chosen

- Four skills in v1.0, and the two new skills in v1.1.
- Release the present state: the power-stage drawing is not finished.
- A version for each skill: six numbers are easy to forget.
- No version number: users then get each commit on `main`, and the gate does not protect them.

## Effect on the issues

| Issue | Effect |
|---|---|
| #14 | It becomes the release issue: set the version, write `CHANGELOG.md`, run the gate, tag `v1.0.0`, and prepare the submission text. Remove the agentskills.io listing. It is blocked by all other items of v1.0. |
| #7, #11 | They do not block v1.0. |
