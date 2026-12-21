# adk-agents-cli-pollen

An ADK agent that answers questions on the 2026 World Cup from BigQuery through the Google-managed BigQuery MCP server, built with the agents-cli skills and a conventions catalog, both pinned to a commit with pollen.

## Description

Companion code of a blog article for the Google Developer Experts community. The agent is built in Antigravity, guided by Agent Skills from two sources:

- [`google/agents-cli`](https://github.com/google/agents-cli): scaffold, ADK code, eval, deploy, observability;
- [`tosun-si/skills-core`](https://github.com/tosun-si/skills-core): Python and documentation conventions.

Both are declared in [`pollen.yaml`](pollen.yaml) and pinned to the commit of a release, instead of being installed by `agents-cli setup` or vendored in the repo.

The article draft is in [`article/article.md`](article/article.md). The companion ADK agent lives in [`worldcup-agent/`](worldcup-agent/README.md).

## Getting started

### Prerequisites

- [pollen](https://github.com/groupbees/pollen) ≥ 0.9.0
- [uv](https://docs.astral.sh/uv/)
- `gcloud` with Application Default Credentials, and read access to the `fifa_world_cup_2026` BigQuery dataset

### Installation

Deploy the pinned skills into `.claude/skills/` and `.agents/skills/`:

```bash
pollen update
```

Check what is deployed, and from which commit:

```bash
pollen list
```

### Usage

Check that every source is pinned to a full commit SHA (offline, CI-friendly):

```bash
pollen validate --config-only --pinned
```

Also verify online that each commit matches the release tag in its `# vX.Y.Z` comment (or sits on a tag/branch upstream):

```bash
pollen validate --pinned
```

See whether a source has a newer release:

```bash
pollen outdated
```
