# ADR-0001: The skills are self-contained, and pyplecs is an optional tool

Date: 2026-12-25. Decided by the repository owner. Ticket: #18.

## Context

- No skill script imports `pyplecs`. All skill scripts use the standard library only.
- `pyplecs` needs `numpy`, `pandas`, `pyarrow` and other packages. It is not on PyPI.
- ADR-0005 of `pyplecs` limits that package to the execution of simulations.
- The documentation MCP server of `pyplecs` reads its answers from `.claude/skills/plecs-expert/references/` in the `pyplecs` repository. That folder is the old copy of our skill. Issue #6 deletes it.
- Two of the copied files, `rpc-api.md` and `cscript.md`, already differ from the files in this repository.

## Decision

1. The skills own the layout code and the reference text. This repository is their only home.
2. `pyplecs` is an optional tool. A skill can recommend it for simulation runs, batches and the result cache. Each skill must also give a path that uses the standard library only.
3. `pyplecs` takes the reference text from this repository. It does not keep its own edited copy.

## Reasons

- The map (#15) requires standard-library skills. A hard dependency breaks that rule and excludes clients without a Python environment.
- Two edited copies drift apart. The two changed files show that this already occurs.

## Alternatives not chosen

- Remove each mention of `pyplecs`: users lose the pointer to batch runs and the cache.
- Move the layout code into `pyplecs`: each user must then install `pyplecs`, and ADR-0005 of `pyplecs` does not allow it.

## Effect on the issues

| Issue | Effect |
|---|---|
| #6 | Before the old folder is deleted, the documentation server must read the text from another source. Without that step, the server has no content. |
| #8 | The power-stage code goes into `skills/plecs-layout/scripts/`. |
| #10 | The skill uses `xmlrpc.client` from the standard library as its base path, and `pyplecs` as the optional path. |
| #12 | See ADR-0002. |
