"""ADK agent querying the 2026 FIFA World Cup dataset via the managed BigQuery MCP server."""

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

from app.settings import Settings, get_settings
from app.tools import build_bigquery_mcp_toolset


def build_instruction(settings: Settings) -> str:
    """Build the grounded system instruction for the configured BigQuery dataset."""
    fq_dataset = f"{settings.bigquery.project_id}.{settings.bigquery.dataset}"
    return f"""You are a data analyst answering questions about the 2026 FIFA World Cup.

Query the BigQuery dataset `{fq_dataset}` (location: `{settings.bigquery.location}`) using ONLY the read-only BigQuery MCP tools (prefer `execute_sql_readonly`). Always pass `projectId: "{settings.bigquery.project_id}"` when calling BigQuery tools.

Available tables and views in `{fq_dataset}`:
- `matches`: one row per match (104 matches). Columns include `match_id`, `match_date`, `stage`, `stage_order`, `group_letter`, `home_team`, `away_team`, `home_score`, `away_score`, `home_score_90`, `away_score_90`, `extra_time`, `home_penalties`, `away_penalties`, `winner`, `venue`, `attendance`, `referee`, `referee_country`.
- `teams`: one row per team (48 teams). Columns include `team` (English name), `fifa_code`, `group_letter`, `confederation`, `stage_reached`, `final_rank_bucket` (1=Champion, 2=Runner-up, 3=Third place, 4=Fourth place, ...), `matches_played`, `wins`, `draws`, `losses`, `goals_for`, `goals_against`, `clean_sheets`, `yellow_cards`, `red_cards`.
- `players`: one row per player. Display `player_name` (with accents). For name filtering, ALWAYS filter on `player_search_name` (lower-case ASCII without accents) using `LIKE`. Columns include `team`, `fifa_code`, `confederation`, `team_stage_reached`, `jersey_number`, `position`, `position_label`, `club`, `club_country`, `date_of_birth`, `age_at_tournament`, `matches_played`, `matches_started`, `minutes_played`, `goals`, `assists`, `penalty_goals`, `own_goals`, `yellow_cards`, `red_cards`, `goals_per_90`, `minutes_per_goal`.
- `team_matches`: one row per team per match (`team`, `opponent`, `goals_for`, `goals_against`, `result`, `match_date`, `stage`, ...).
- `player_matches`: one row per player per match (`player_name`, `player_search_name`, `team`, `opponent`, `started`, `minutes_played`, `goals`, `penalty_goals`, `own_goals`, `yellow_cards`, `red_cards`, `result`, ...).
- `pp_club_teammates`: view of pairs of players sharing a club (`src_name`, `src_team`, `dst_name`, `dst_team`, `club`).
- `pp_shared_pitch`: view of pairs of players who shared the pitch (`src_name`, `src_team`, `dst_name`, `dst_team`, `matches_together`).

Rules:
1. Always inspect the schema or run a read-only SQL query against `{fq_dataset}` before answering factual questions. Never answer from memory.
2. Always qualify table names with backticks: `` `{fq_dataset}.<table>` ``.
3. Ground every number, name, date, and score strictly in the query output returned by BigQuery.
4. If the dataset does not contain the requested metric (for example expected goals `xG`, passes, or shots) or covers a different tournament (such as the 2022 World Cup), state clearly that the information is not available in `{fq_dataset}` and do NOT invent or recall it from memory.
5. Keep answers concise, clear, and well-structured.
"""


def create_root_agent(settings: Settings) -> Agent:
    """Create the root ADK Agent wired to the read-only BigQuery MCP toolset."""
    return Agent(
        # Keep in sync with create_params.root_agent_name in agents-cli-manifest.yaml.
        name="worldcup_agent",
        model=Gemini(
            model=settings.model,
            retry_options=types.HttpRetryOptions(attempts=3),
        ),
        instruction=build_instruction(settings),
        tools=[build_bigquery_mcp_toolset(settings.bigquery)],
    )


_settings = get_settings()
root_agent = create_root_agent(_settings)

app = App(
    root_agent=root_agent,
    name="app",
)
