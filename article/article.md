# Pin your agent's skills to a commit: building an ADK agent with agents-cli, Antigravity and pollen

<!-- Draft. Audience: GDE / Google Cloud community. Tool: Antigravity.
     [TBD] marks what must come from the real run: generated code, outputs, screenshots. -->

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

> Disclosure: I am the author of pollen.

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

[TBD: screenshot — Antigravity listing the 14 skills of the workspace]

The prompt says *what*, never *how*; the how is in the skills:

> [TBD: final prompt] Build an ADK agent that answers questions on the 2026 World Cup
> from the BigQuery dataset `fifa_world_cup_2026`, through the managed BigQuery MCP
> server. Read-only. Evaluate it on five questions.

What to show, skill by skill:

- **`google-agents-cli-workflow`** plans the agent: [TBD: the plan it produced].
- **`google-agents-cli-scaffold`** creates the project: [TBD: the command it ran and the
  files it generated].
- **`google-agents-cli-adk-code`** wires the MCP toolset. [TBD: did it pick the managed
  server, Agent Registry or MCP Toolbox on its own? Show the generated `agent.py`.]
  Two lessons from earlier projects worth checking in the result: keep only the
  read-only BigQuery tools, and drop the tool-name prefix when there is a single MCP
  server — otherwise the model sometimes calls the unprefixed name and the tool is "not
  found".
- **`python-pydantic-settings` / `python-typing-models`** from the team catalog shape the
  configuration and the types: [TBD: excerpt].
- **`google-agents-cli-eval`** writes the eval cases and runs them: [TBD: scores].

[TBD: a run of the agent — question, generated SQL, answer]

## 5. Upgrading on purpose

A new agents-cli release comes out. You want it — but reviewed, and not on day one.

```bash
pollen outdated
```

```
[TBD: real output once a newer release exists]
```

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
`github.com/google/agents-cli`. [TBD, once shipped: pollen checks that a pinned commit is
the commit of a release tag of the upstream repository, and that the `# vX.Y.Z` comment
names that tag — show the error on this pull request.]

## 7. Takeaways

- A skill is code your coding agent executes: treat it as a dependency.
- Pin it to a **commit**, not a tag or a branch; keep the tag in a comment.
- Declare it instead of copying it: one `pollen.yaml` for Google's skills and your own,
  the deployed skills gitignored.
- Upgrade through reviewed one-line pull requests, with a grace period.
- Check the pin in CI.

Next in the series: the same agent, with the semantics moved out of the prompt into a
Conversational Analytics data agent.

[TBD: links to the repo, pollen, agents-cli, skills-core; blog-article-footer]
