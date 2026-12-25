# ADR-0002: Version 1.0 has no new MCP server

Date: 2026-12-25. Decided by the repository owner. Ticket: #23.

## Context

Ticket #23 gives one reason for a server: clients without a shell, such as claude.ai, cannot run the scripts. The facts do not support that reason.

- Custom skills in claude.ai need code execution, and the platform runs the bundled scripts with it ([skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview), [skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude), read 2026-12-25). We did not test our scripts there.
- claude.ai connects only to servers on the public internet. It cannot use a local stdio server ([custom connectors](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp), read 2026-12-25).
- `pyplecs` has a simulation server, `pyplecs-mcp-sim`, with 10 tools. They submit, follow, read and cancel a simulation (ADR-0011 of `pyplecs`).
- No server has a tool for lint, preview or score.

## Decision

1. This repository does not ship an MCP server in v1.0.
2. Agents run lint, preview and score as scripts.
3. The README tells users how to add `pyplecs-mcp-sim` to a client that uses MCP.

## Reasons

- A local server does not help claude.ai, which was the main example in the ticket.
- The simulation part exists. A second server is more code to test and document for each client.
- We know of no user who has MCP but no shell.

## Alternatives not chosen

- Add lint, preview and score to `pyplecs`: that package then depends on the skill files.
- Write a small server here: the cost is the same as above, and it also needs its own tests.

## Revisit when

A user reports a client that has MCP and no shell, and needs lint, preview or score.

## Effect on the issues

| Issue | Effect |
|---|---|
| #12 | The scope becomes one README section: install `pyplecs[mcp]`, declare `pyplecs-mcp-sim` for Claude Code and for one other client, and run one simulation as the check. No `.mcp.json` goes into the plugin. |
| #14 | The submission has no server to describe. |
