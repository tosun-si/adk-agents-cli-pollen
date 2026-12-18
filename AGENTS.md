<!-- agents-md-manager:start — managed section, do not edit by hand -->
# adk-agents-cli-pollen — Project context

> Project-level context for AI coding agents (Antigravity, GitHub Copilot, Claude
> Code, Cursor…). **Conventions live in the referenced skills; this file only holds
> what is NOT in a skill and NOT derivable from code.**

## Identity

- **Domain**: blog article (GDE community) + companion code
- **Project**: adk-agents-cli-pollen
- **Purpose**: build an ADK agent querying the 2026 World Cup data in BigQuery through the Google-managed BigQuery MCP server, guided by the agents-cli skills and a conventions catalog, both pinned to a commit with pollen
- **Repo layout**: standalone repo; the article lives in `article/`

## Conventions — source of truth (referenced, NOT copied)

This repo follows these catalog skills. Change a convention there, not here:

- `google-agents-cli-workflow`, `google-agents-cli-scaffold`, `google-agents-cli-adk-code`, `google-agents-cli-eval` — how the ADK agent is planned, scaffolded, written and evaluated
- `python-uv-direnv` / `direnv-local-env` — uv project, local env
- `python-pydantic-settings` / `python-typing-models` — settings and typing
- `unit-test-given-when-then` — unit tests
- `readme-manager` / `agents-md-manager` — project docs

## Project specifics (not in any skill, not derivable from code)

- **Tracker**: none yet
- **Cloud projects**: none yet
- **Service accounts**: none yet
- **Non-obvious decisions**:
  - Skills come only from `pollen.yaml` (commit-pinned) → `pollen update`. Never run `agents-cli setup` / `agents-cli update`, never commit `.claude/skills/` or `.agents/skills/`, never edit a deployed skill.
  - Data: dataset `fifa_world_cup_2026` (built by the sibling repo `adk-a2ui-copilotkit/data/`), read through the Google-managed BigQuery MCP server (read-only tools, no tool-name prefix), not MCP Toolbox. A mock is allowed in tests and evals only, never in the demo.
  - No frontend: the article is about the toolchain, the agent stays minimal.

## Docs in sync

When a change makes one of these docs stale or incomplete, update it **in the same
PR**; leave the others untouched:

- `README.md` — install, configuration, run, test or deploy steps changed (`readme-manager`)
- `AGENTS.md` — a project specific above changed (`agents-md-manager`)
<!-- agents-md-manager:end -->

<!-- Free zone — add durable, project-specific notes below. -->
<!-- Keep code-derivable facts (structure, deps, schedule) OUT. -->
