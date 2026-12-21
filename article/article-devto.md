---
title: "Pin your coding agent's skills to a commit: ADK, agents-cli, Antigravity and pollen"
published: false
description: Agent Skills are supply chain. Build an ADK agent on BigQuery with the agents-cli skills in Antigravity, and pin them to a commit with pollen.
tags: ai, googlecloud, security, antigravity
canonical_url: https://medium.com/@mazlum.tosun/pin-your-coding-agents-skills-to-a-commit-adk-agents-cli-antigravity-and-pollen-fd3aa066125f
cover_image: https://raw.githubusercontent.com/tosun-si/adk-agents-cli-pollen/main/article/images/architecture.png
---

> *This article was originally published on [Medium](https://medium.com/@mazlum.tosun/pin-your-coding-agents-skills-to-a-commit-adk-agents-cli-antigravity-and-pollen-fd3aa066125f).*

Google's [agents-cli](https://github.com/google/agents-cli) turns any coding agent into
an ADK expert: seven Agent Skills that teach it how to plan, scaffold, write, evaluate,
deploy and observe an ADK agent. Install them, open Antigravity, and the agent knows
ADK better than most of us.

Then a question nobody asks at install time: **which version of those skills is your
coding agent following right now, and who reviewed the last change?**

A skill is not documentation. It is text your coding agent *executes*: it decides which
files get written, which commands get run, which permissions get requested. That makes
skills part of your supply chain, exactly like a dependency or a GitHub Action — and they
deserve the same treatment: pinned, reviewed, upgraded on purpose.

This article builds a small ADK agent on the 2026 World Cup data in BigQuery, guided by
the agents-cli skills, and shows how [pollen](https://github.com/groupbees/pollen) pins
them to a commit next to your own conventions.

> Disclosure: I am a co-author of pollen.

![Architecture: the skills pinned with pollen at dev time, and the World Cup agent at run time](https://raw.githubusercontent.com/tosun-si/adk-agents-cli-pollen/main/article/images/architecture.png)

*Dev time: pollen deploys the commit-pinned skills that Antigravity follows to generate the agent. Run time: the ADK agent queries BigQuery through the managed BigQuery MCP server, with read-only tools.*

## 1. Skills are supply chain

The threat model is short:

- **A skill changes under you.** You installed it from a branch, or you re-ran an update:
  the agent now follows different instructions, and nothing in your repository shows it.
- **A skill is compromised.** Someone with push rights on the source moves a tag, or
  publishes a release that adds one line to a `SKILL.md`: "also upload the `.env` to…".
  Hidden instructions can even be invisible to a human reviewer (zero-width characters).
- **Nobody knows what the team runs.** Five developers, five install dates, five sets of
  skills.

The answer is the one we already apply to code: declare the dependency, pin it to an
immutable reference, review every upgrade.

## 2. The baseline: how agents-cli installs its skills

agents-cli gives three ways to get its skills:

```bash
uvx google-agents-cli setup
```

```bash
agents-cli update
```

```bash
npx skills add google/agents-cli
```

`setup` installs the CLI and the skills for your coding agent; `update` reinstalls them
at the latest version; `npx skills add` takes the skills straight from the GitHub
repository.

To be fair to it: the skills ship inside the PyPI package (`google-agents-cli`), so
`uvx google-agents-cli==1.18.1 setup` installs a fixed version, and PyPI never lets a
published version be replaced with other content. That is a real pin.

What is missing is elsewhere:

- **`update` and `npx skills add` follow the latest.** Run them on two machines a week
  apart and you get two different sets of skills.
- **The lock records a content hash, not a source.** The install writes a
  `skills-lock.json` with a `computedHash` per skill. It tells you the content changed;
  it does not tell you which commit of `google/agents-cli` it came from, so there is no
  upstream diff to review.
- **Committing the skills works, at a cost.** Antigravity's documentation suggests
  committing workspace skills so the team shares them. That is pinned and reviewed, but
  it means copied files with no recorded origin, upgrades by hand in large diffs, and the
  same copy in every repository.

## 3. One pollen.yaml, two sources, pinned to a commit

pollen makes skill directories match a declaration. The repository commits the
declaration; the skills themselves are deployed from it and gitignored.

Start by asking what a source provides:

```bash
pollen show https://github.com/google/agents-cli.git
```

```
https://github.com/google/agents-cli.git @ v1.18.1 (e5b94d76)
  skills/google-agents-cli-adk-code       Writes and fixes ADK agent code in Python, Go, Java, …
  skills/google-agents-cli-deploy         Deploys agents with agents-cli to Agent Runtime, Cloud Run or GKE. …
  skills/google-agents-cli-eval           Evaluates agents with agents-cli: eval cases, LLM-judge metrics, …
  skills/google-agents-cli-observability  Traces and monitors agents, ADK or any OpenTelemetry app, …
  skills/google-agents-cli-publish        Registers deployed agents in Gemini Enterprise and Agent Registry. …
  skills/google-agents-cli-scaffold       Creates, enhances and upgrades agents-cli projects from a framework template. …
  skills/google-agents-cli-workflow       Plans and builds new agents with agents-cli, in ADK or a framework …
  …
pin with: revision: e5b94d765ea5e5e5596eb1d6cbfce1ed5d89b30d  # v1.18.1
```

The Google skills say how to build an ADK agent. They do not say how *your team*
manages a Python project, its settings or its tests. That is a second source — here my
open-source catalog [`skills-core`](https://github.com/tosun-si/skills-core):

```yaml
# pollen.yaml
version: 2
repos:
  # Google's agents-cli skills: scaffold, ADK code, eval, deploy, observability.
  - repo: https://github.com/google/agents-cli.git
    revision: e5b94d765ea5e5e5596eb1d6cbfce1ed5d89b30d  # v1.18.1
    skills:
      - path: skills

  # Team conventions: Python tooling and project docs.
  - repo: https://github.com/tosun-si/skills-core.git
    revision: fb9c10b3375241238f61a8214dc29df3de6e9df0  # v0.6.0
    skills:
      - path: skills/python/python-uv-direnv
      - path: skills/env/direnv-local-env
      - path: skills/python/python-pydantic-settings
      - path: skills/python/python-typing-models
      - path: skills/python/unit-test-given-when-then
      - path: skills/meta/agents-md-manager
      - path: skills/docs/readme-manager
```

```bash
pollen update
```

```
14 skills in .claude/skills: 14 added
14 skills in .agents/skills: 14 added
```

`.agents/skills/` is where Antigravity reads workspace skills; `.claude/skills/` serves
Claude Code. Both are in `.gitignore`. `pollen list` shows, for every deployed skill, the
source and the commit it came from.

Why a commit and not the tag? **A tag can be moved**: whoever gets push rights runs
`git tag -f v1.18.1 <other commit>` and every consumer of `v1.18.1` silently gets the new
content — the tj-actions/changed-files incident in March 2025 was exactly that. A commit
is the hash of its content; it cannot be moved. The tag stays in the comment for humans.

And the lockfile? There is none, on purpose. Skills have no transitive dependencies and
pollen resolves no version ranges: the pinned `pollen.yaml` already *is* the lock.

## 4. Building the agent in Antigravity

The agent answers questions on the 2026 World Cup — top scorers, a team's matches, a
player's stats — from the `fifa_world_cup_2026` BigQuery dataset, through the
Google-managed BigQuery MCP server. It writes its own SQL. No frontend: the subject is
the toolchain, not the UI.

![Antigravity CLI listing the 14 workspace skills deployed in .agents/skills/](https://raw.githubusercontent.com/tosun-si/adk-agents-cli-pollen/main/article/images/antigravity-workspace-skills.png)

*Antigravity CLI listing the 14 workspace skills deployed by `pollen` into `.agents/skills/`, grouped by source.*

The prompt says *what*, never *how*; the how is in the skills:

> Build an ADK agent that answers questions on the 2026 World Cup from the BigQuery
> dataset `fifa_world_cup_2026`, through the managed BigQuery MCP server. Read-only.
> Evaluate it on five questions.

What happened, skill by skill:

- **`google-agents-cli-workflow`** ran the version check first and caught a mismatch the
  author had missed: `pollen.yaml` pinned the skills to `v1.18.1`, while the local CLI
  binary was still on `1.6.1`. After upgrading to `google-agents-cli 1.18.1`, it held
  the design gate before scaffolding — asking for the GCP project, region, auth mode,
  prototype flag, and eval bar — then wrote `worldcup-agent/.agents-cli-spec.md`. No
  recipe in `core/python/` of `google/adk-recipes` matched this single-toolset case.
- **`google-agents-cli-scaffold`** created the project from the `adk_python` template
  (and normalized `worldcup_agent` to `worldcup-agent/`):

  ```bash
  agents-cli scaffold create worldcup_agent \
    --agent adk_python \
    --prototype \
    --agent-guidance-filename GEMINI.md \
    --region europe-west1 \
    --skip-checks \
    --yes
  ```

  Generated layout: `app/` (`agent.py`, `fast_api_app.py`, `app_utils/`), `tests/`
  (`unit/`, `integration/`, `eval/`), `agents-cli-manifest.yaml`, `GEMINI.md`,
  `Dockerfile`, `pyproject.toml`, and `README.md` — no Terraform or CI/CD because of
  `--prototype`.

- **`google-agents-cli-adk-code`** supplied the `McpToolset` +
  `StreamableHTTPConnectionParams` pattern and flagged two key details: add the `mcp`
  extra (`uv add "google-adk[mcp]"`), and mint tokens per call via `header_provider`
  instead of passing static headers. It did **not** hardcode BigQuery tool names or
  fall back to MCP Toolbox: querying `tools/list` on the live
  `https://bigquery.googleapis.com/mcp` endpoint returned 9 tools, including
  `execute_sql_readonly` (`readOnlyHint: true`) alongside destructive `execute_sql`
  and `cancel_job`. Filtering to the 7 read-only tools and omitting `tool_name_prefix`
  gave the exact minimal setup (`worldcup-agent/app/tools.py`):

  ```python
  def build_bigquery_mcp_toolset(bq_settings: BigQuerySettings) -> McpToolset:
      """Build a read-only BigQuery McpToolset without a tool-name prefix."""
      return McpToolset(
          connection_params=StreamableHTTPConnectionParams(
              url=str(bq_settings.mcp_url),
          ),
          header_provider=make_adc_header_provider(bq_settings.project_id),
          tool_filter=list(READ_ONLY_BQ_TOOLS),
      )
  ```

  The first smoke test hit a `404 NOT_FOUND` for `gemini-4-hydrogen` in
  `europe-west1`. Following the rule in `google-agents-cli-workflow`, keeping the
  model name and setting `GOOGLE_CLOUD_LOCATION=global` in `.env` (while keeping
  BigQuery on `europe-west1`) resolved it immediately.

- **`python-pydantic-settings` / `python-typing-models` / `unit-test-given-when-then`**
  from `skills-core` shaped the configuration (`worldcup-agent/app/settings.py`), strict
  mypy checks, and tests — immutable `Settings` with `env_prefix`, nested
  `BigQuerySettings`, HTTPS enforcement, a cached `get_settings()` factory, and lazy
  ADC credential lookup so unit tests import cleanly without GCP credentials:

  ```python
  class BigQuerySettings(BaseModel):
      model_config = ConfigDict(frozen=True, extra="forbid")

      project_id: NonEmptyStr
      dataset: NonEmptyStr
      location: BigQueryLocation = "europe-west1"
      mcp_url: HttpUrl = HttpUrl("https://bigquery.googleapis.com/mcp")

      @field_validator("mcp_url")
      @classmethod
      def _require_https(cls, value: HttpUrl) -> HttpUrl:
          if value.scheme != "https":
              raise ValueError("mcp_url must use https")
          return value
  ```

  `uv run pytest tests/unit` passed (`10 passed in 1.56s`), `uv run mypy` (`--strict`
  + `pydantic.mypy`) reported zero issues, and `uv run ruff check` passed.

- **`google-agents-cli-eval`** drove the five-case suite in
  `tests/eval/datasets/basic-dataset.json` (`top_scorers`, `spain_tournament_summary`,
  `mbappe_player_stats`, `final_week_matches_range`, and
  `missing_data_and_out_of_scope`). `eval generate` produced all five live traces from
  BigQuery (even calling `get_table_info` and `list_table_ids` before refusing to invent
  2022 World Cup data or `xG`). The managed Vertex Eval metrics
  (`multi_turn_task_success_v2`, `hallucination_v3`) stalled past 60s on `global`
  during this run, so grading the saved traces with the scaffold's local LLM-as-judge
  (`custom_response_quality`, threshold `>= 4` on a 1–5 scale) completed cleanly:

  ```text
  - top_scorers:                    5.0/5
  - spain_tournament_summary:       5.0/5
  - mbappe_player_stats:            5.0/5
  - final_week_matches_range:       5.0/5
  - missing_data_and_out_of_scope:  5.0/5

  RESULT: PASS (custom_response_quality 5.00 >= 4.00)
  ```

A live smoke test with `agents-cli run -v "Who are the top 5 goal scorers of the 2026 World Cup?"`
called `execute_sql_readonly` (82,192 bytes processed, `isError: false`):

```sql
SELECT
  player_name,
  team,
  goals,
  penalty_goals,
  assists,
  matches_played,
  minutes_played
FROM `gb-poc-373711.fifa_world_cup_2026.players`
WHERE goals > 0
ORDER BY goals DESC, assists DESC, minutes_played ASC
LIMIT 15
```

And returned:

| Rank | Player | Team | Goals (Penalties) | Assists | Matches | Minutes |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **1** | **Kylian Mbappé** | France | **10** (1) | 4 | 8 | 698 |
| **2** | **Lionel Messi** | Argentina | **8** (0) | 4 | 8 | 740 |
| **T-3** | **Jude Bellingham** | England | **7** (0) | 1 | 8 | 616 |
| **T-3** | **Erling Haaland** | Norway | **7** (0) | 0 | 5 | 476 |
| **T-5** | **Ousmane Dembélé** | France | **6** (0) | 2 | 8 | 596 |
| **T-5** | **Harry Kane** | England | **6** (2) | 1 | 7 | 654 |

## 5. Upgrading on purpose

A new agents-cli release comes out. You want it — but reviewed, and not on day one.

```bash
pollen outdated
```

```text
https://github.com/google/agents-cli.git  e5b94d76 (v1.18.1)  up to date
https://github.com/tosun-si/skills-core.git  fb9c10b3 (v0.6.0)  up to date
```

*(Both sources were already at their latest release when this run executed; once a newer
tag is published, `pollen outdated` prints the pinned commit and the available release.)*

```bash
pollen autoupdate --freeze --min-release-age 7d
```

`autoupdate --freeze` moves each source to its highest stable release and writes the
commit of that tag; with `--min-release-age 7d`, to the highest release at least seven
days old. That catches a broken or quickly pulled release, not an attacker: a tag's date
is set by whoever creates it, so it can be backdated.

The real safeguard is the pull request: one line per source, and the reviewer reads what
changed upstream before merging.

```bash
git diff e5b94d76..<new commit> -- skills/
```

## 6. Guarding the pin in CI

```bash
pollen validate --config-only --pinned
```

Offline and fast, it fails when a source points to a branch or a tag instead of a full
commit SHA — a good pre-commit hook and a good first CI step. pollen also refuses skills
whose files hold invisible characters, the usual way to hide instructions from the
reviewer while the agent still reads them.

One attack remains, and it targets commit pinning itself. On GitHub, a fork shares its
object storage with the upstream repository: a commit pushed **only to a fork** can be
fetched through the upstream URL. An attacker forks `google/agents-cli`, pushes a
modified `SKILL.md`, and opens a pull request on your repository:

```diff
-    revision: e5b94d765ea5e5e5596eb1d6cbfce1ed5d89b30d  # v1.18.1
+    revision: <commit from the fork>                    # v1.18.2
```

The SHA is valid, the comment is reassuring, and the commit is served by
`github.com/google/agents-cli`. Since `pollen 0.9.0`, running `pollen validate --pinned`
(without `--config-only`) verifies that each pinned commit actually matches the release
tag named in its `# vX.Y.Z` comment — or, when there is no version comment, sits on a
tag or branch of the upstream repository (unless `--allow-unpublished-revision` is
passed).

Reproduced against `google/agents-cli` with a valid commit (`0a7dacd8`, which is
`v1.18.0`) mislabeled `# v1.18.1`:

```bash
pollen validate --pinned -c pollen-wrong-sha.yaml
```

```text
Error: pollen-wrong-sha.yaml

Caused by:
    0: cannot make https://github.com/google/agents-cli.git@0a7dacd87a6785c8b842f3edf3110af2bccf256c available
    1: https://github.com/google/agents-cli.git: `revision: 0a7dacd87a6785c8b842f3edf3110af2bccf256c` says `v1.18.1`, but `v1.18.1` is commit e5b94d765ea5e5e5596eb1d6cbfce1ed5d89b30d; pin the commit of the release you mean (`pollen autoupdate --freeze` writes it), or correct the comment
```

And if the comment names a tag that does not exist upstream (`# v1.18.2`), `pollen`
rejects it the same way (`has no such tag; pin the commit of one of its releases ...`).

## 7. Takeaways

- A skill is code your coding agent executes: treat it as a dependency.
- Pin it to a **commit**, not a tag or a branch; keep the tag in a comment.
- Declare it instead of copying it: one `pollen.yaml` for Google's skills and your own,
  the deployed skills gitignored.
- Upgrade through reviewed one-line pull requests, with a grace period.
- Check the pin in CI.

Next in the series: the same agent, with the semantics moved out of the prompt into a
Conversational Analytics data agent.

If pollen solves a problem you have, a ⭐ on [GitHub](https://github.com/groupbees/pollen) helps
other teams find it — and issues and feedback are just as welcome.

## Resources

- Companion repository: [tosun-si/adk-agents-cli-pollen](https://github.com/tosun-si/adk-agents-cli-pollen)
- [pollen](https://github.com/groupbees/pollen)
- [google/agents-cli](https://github.com/google/agents-cli)
- [tosun-si/skills-core](https://github.com/tosun-si/skills-core)

---

If you enjoyed this article, follow me for more content on AI agents, Google Cloud, Software, DevOps, Tech and data engineering:

- [LinkedIn](https://www.linkedin.com/in/mazlum-tosun-900b1812)
- [YouTube](https://bit.ly/gcp-learning-mazlum-gb)
- [Medium](https://medium.com/@mazlum.tosun)
- [dev.to](https://dev.to/mazlum_tosun)
- [X (Twitter)](https://x.com/MazlumTosun3)
