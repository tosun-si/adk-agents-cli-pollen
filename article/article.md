# <Title TBD> — Pin your agent's skills to a commit: ADK, agents-cli and pollen

<!-- Draft. Audience: GDE / Google Cloud community. Tool: Antigravity. -->

## 1. Skills are supply chain

<!-- A skill is text your coding agent executes. Who wrote it, which version, who reviewed the change? -->

## 2. The baseline: how agents-cli installs its skills

<!-- `uvx google-agents-cli setup`, `agents-cli update`, `npx skills add google/agents-cli`.
     The skills-lock.json: a content hash per skill, no commit.
     The vendoring advice: pinned and reviewed, but copied files, no provenance, noisy updates.
     Be fair: `google-agents-cli==X.Y.Z` is immutable on PyPI. -->

## 3. One pollen.yaml, two sources, pinned to a commit

<!-- agents-cli (Google) + skills-core (conventions). `revision: <sha>  # vX.Y.Z`.
     `pollen show`, `pollen update`, `pollen list`. Gitignored targets. -->

## 4. Building the agent in Antigravity

<!-- ADK + the managed BigQuery MCP server on fifa_world_cup_2026. Let the adk-code skill propose the wiring.
     workflow → scaffold → adk-code → eval. The agent writes its own SQL (contrast with the CA article). -->

## 5. Upgrading on purpose

<!-- `pollen outdated`, `pollen autoupdate --freeze --min-release-age 7d`.
     A one-line PR; the reviewer reads `git diff <old>..<new>` upstream. -->

## 6. Guarding the pin in CI

<!-- `pollen validate --pinned`. Hidden-character detection.
     The impostor commit (a fork's SHA served by the upstream URL) and how pollen rejects it.
     Requires the reachability check: ship it before publishing. -->

## 7. Takeaways

<!-- Pollen = the guarantees of vendoring, without the copied files. -->
