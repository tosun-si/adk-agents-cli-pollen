# worldcup-agent

ADK Python agent that answers questions about the 2026 FIFA World Cup from the `fifa_world_cup_2026` BigQuery dataset through the Google-managed BigQuery MCP server (read-only tools, no tool-name prefix).

## Description

Companion agent scaffolded with `agents-cli` `1.18.1` (`adk_python`, `--prototype`) and guided by skills pinned in [`../pollen.yaml`](../pollen.yaml). See [`../README.md`](../README.md) for the repo-level skill setup and [`../AGENTS.md`](../AGENTS.md) for durable project rules.

## Getting started

### Prerequisites

- [uv](https://docs.astral.sh/uv/)
- `google-agents-cli` `~= 1.18.1` (`uv tool install "google-agents-cli~=1.18.1"`)
- `gcloud` with Application Default Credentials and read access to the `fifa_world_cup_2026` BigQuery dataset

### Installation

```bash
uv sync --extra eval
```

### Configuration

Copy `.env.example` to `.env` and fill in your GCP project ID:

```bash
cp .env.example .env
```

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GOOGLE_CLOUD_PROJECT` | yes | — | GCP project used by Vertex AI |
| `GOOGLE_CLOUD_LOCATION` | yes | `global` | Vertex AI location (`gemini-4-hydrogen` requires `global`) |
| `GOOGLE_GENAI_USE_VERTEXAI` | yes | `true` | Enable Vertex AI backend in `google-genai` |
| `WORLDCUP_AGENT_BIGQUERY__PROJECT_ID` | yes | — | GCP project hosting BigQuery dataset and quota |
| `WORLDCUP_AGENT_BIGQUERY__DATASET` | yes | — | BigQuery dataset name (`fifa_world_cup_2026`) |
| `WORLDCUP_AGENT_BIGQUERY__LOCATION` | no | `europe-west1` | BigQuery dataset location |
| `WORLDCUP_AGENT_BIGQUERY__MCP_URL` | no | `https://bigquery.googleapis.com/mcp` | Google-managed BigQuery MCP endpoint (HTTPS required) |
| `WORLDCUP_AGENT_MODEL` | no | `gemini-4-hydrogen` | Gemini model name |

### Usage

Run a single prompt from the terminal:

```bash
agents-cli run -v "Who are the top 5 goal scorers of the 2026 World Cup?"
```

Launch the local playground UI:

```bash
agents-cli playground
```

Run the evaluation suite:

```bash
agents-cli eval run
```

## Development

```bash
uv run pytest tests/unit
```

```bash
uv run mypy app/settings.py app/tools.py app/agent.py tests/unit/test_settings.py
```

```bash
uv run ruff check app/settings.py app/tools.py app/agent.py tests/unit/test_settings.py
```
