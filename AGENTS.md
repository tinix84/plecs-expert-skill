# plecs-expert-skill: entry file

This repository holds four Agent Skills for PLECS, and the tools that keep them correct. The product is `skills/`.

## Where things live

| Folder | What it holds |
|---|---|
| `skills/` | the product: one folder per skill, each with its own `SKILL.md` |
| `tests/` | unit tests, and integration tests that need PLECS on `localhost:1080` |
| `maintainer/` | the jobs that refresh the skills from PLECS ([CONTEXT.md](maintainer/CONTEXT.md)) |
| `docs/` | research, design and plan records ([CONTEXT.md](docs/CONTEXT.md)) |
| `tools/` | `install.py` and `package.py`, for users of the skills |
| `.claude-plugin/` | plugin and marketplace manifests, with the version number |

## Route by task

| If the task is | Go to | Check |
|---|---|---|
| use PLECS, or find which skill applies | [plecs-expert](skills/plecs-expert/SKILL.md) | the check in that skill |
| change a skill or a layout script | the `SKILL.md` of that skill, then the matching file in `tests/` | the commit check below |
| change the drawing rules | [conventions.md](skills/plecs-layout/references/conventions.md) | the commit check below |
| refresh tables for a new PLECS version | [REFRESH.md](maintainer/REFRESH.md) | step 6 of that file |
| add or repair block geometry | [geometry/CONTEXT.md](maintainer/geometry/CONTEXT.md) | the check in that file |
| find why a rule or a score weight exists | [docs/CONTEXT.md](docs/CONTEXT.md) | none, read only |
| store text or tables from Plexim | [LICENSE-NOTES.md](LICENSE-NOTES.md) | its table lists the new file |
| install or package the skills | [README.md](README.md) | `python tools/package.py` writes one zip per skill |
| find the status of the work | the GitHub issues of this repository | none, read only |

## Commit check

1. Run `agentskills validate skills/<name>` for every skill.
2. Run `pytest -q`. The integration tests skip if PLECS is not running, so read the skip count.
3. If you changed a layout script, run the tests with PLECS open. CI has no PLECS and cannot find these failures.

## Rules

- `skills/` must stay agent-agnostic: plain `SKILL.md` per the Agent Skills spec (agentskills.io), no tool names of one particular agent, scripts invoked as `python scripts/<name>.py`, standard library only.
- Do not move or rename `skills/`, its subfolders or `tools/install.py`. The plugin, the install commands and other repositories use these paths.
- Do not commit Plexim demo models, manual text, or the generated calibration sheet (`maintainer/geometry/build/`). Commit only our own prose, facts, and measured numbers.
- Do not commit models or data from client projects.
- PLECS Goto/From/Label `Visibility`: `"2"` is schematic-local, `"1"` is global (verified in PLECS 4.9).

There is no root `CONTEXT.md`, because the table above is the full route. That name stays free for a glossary.
