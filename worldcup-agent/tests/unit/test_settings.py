"""Unit tests for configuration validation and BigQuery MCP helpers."""

import pytest
from pydantic import HttpUrl, ValidationError

from app.settings import READ_ONLY_BQ_TOOLS, BigQuerySettings, Settings
from app.tools import build_mcp_headers


@pytest.mark.parametrize(
    "env_vars",
    [
        # --- Case 1: required fields with default model, location and MCP URL ---
        {
            "WORLDCUP_AGENT_BIGQUERY__PROJECT_ID": "gb-poc-373711",
            "WORLDCUP_AGENT_BIGQUERY__DATASET": "fifa_world_cup_2026",
        },
        # --- Case 2: explicit model, location and custom HTTPS MCP endpoint ---
        {
            "WORLDCUP_AGENT_MODEL": "gemini-4-hydrogen",
            "WORLDCUP_AGENT_BIGQUERY__PROJECT_ID": "my-project",
            "WORLDCUP_AGENT_BIGQUERY__DATASET": "fifa_world_cup_2026",
            "WORLDCUP_AGENT_BIGQUERY__LOCATION": "EU",
            "WORLDCUP_AGENT_BIGQUERY__MCP_URL": "https://bigquery.googleapis.com/mcp",
        },
    ],
)
def test_given_valid_env_vars_when_load_settings_then_no_error(
    monkeypatch: pytest.MonkeyPatch,
    env_vars: dict[str, str],
) -> None:
    # GIVEN
    for key in (
        "WORLDCUP_AGENT_MODEL",
        "WORLDCUP_AGENT_BIGQUERY__PROJECT_ID",
        "WORLDCUP_AGENT_BIGQUERY__DATASET",
        "WORLDCUP_AGENT_BIGQUERY__LOCATION",
        "WORLDCUP_AGENT_BIGQUERY__MCP_URL",
    ):
        monkeypatch.delenv(key, raising=False)
    for key, value in env_vars.items():
        monkeypatch.setenv(key, value)

    # WHEN
    result = Settings(_env_file=None)

    # THEN
    assert result.bigquery.project_id == env_vars["WORLDCUP_AGENT_BIGQUERY__PROJECT_ID"]
    assert result.bigquery.dataset == env_vars["WORLDCUP_AGENT_BIGQUERY__DATASET"]
    assert result.bigquery.mcp_url.scheme == "https"


@pytest.mark.parametrize(
    "payload",
    [
        # --- Case 1: empty project_id ---
        {
            "project_id": "   ",
            "dataset": "fifa_world_cup_2026",
        },
        # --- Case 2: empty dataset ---
        {
            "project_id": "gb-poc-373711",
            "dataset": "",
        },
        # --- Case 3: unsupported BigQuery location ---
        {
            "project_id": "gb-poc-373711",
            "dataset": "fifa_world_cup_2026",
            "location": "mars-west1",
        },
        # --- Case 4: insecure HTTP MCP URL ---
        {
            "project_id": "gb-poc-373711",
            "dataset": "fifa_world_cup_2026",
            "mcp_url": "http://bigquery.googleapis.com/mcp",
        },
        # --- Case 5: unexpected extra field ---
        {
            "project_id": "gb-poc-373711",
            "dataset": "fifa_world_cup_2026",
            "unknown_key": "value",
        },
    ],
)
def test_given_invalid_bigquery_settings_when_validate_then_error(
    payload: dict[str, object],
) -> None:
    # WHEN / THEN
    with pytest.raises(ValidationError):
        BigQuerySettings.model_validate(payload)


def test_given_http_mcp_url_when_validate_then_raises_error_with_message() -> None:
    # WHEN / THEN
    with pytest.raises(ValidationError) as exc:
        BigQuerySettings(
            project_id="gb-poc-373711",
            dataset="fifa_world_cup_2026",
            mcp_url=HttpUrl("http://bigquery.googleapis.com/mcp"),
        )
    assert "mcp_url must use https" in str(exc.value)


def test_given_read_only_tool_filter_when_inspected_then_excludes_write_tools() -> None:
    # GIVEN
    forbidden_tools = {"execute_sql", "cancel_job"}

    # WHEN
    configured_tools = set(READ_ONLY_BQ_TOOLS)

    # THEN
    assert "execute_sql_readonly" in configured_tools
    assert configured_tools.isdisjoint(forbidden_tools)


def test_given_token_and_project_when_build_mcp_headers_then_sets_auth_and_quota() -> (
    None
):
    # GIVEN
    access_token = "ya29.test-token"
    project_id = "gb-poc-373711"

    # WHEN
    headers = build_mcp_headers(access_token=access_token, project_id=project_id)

    # THEN
    assert headers == {
        "Authorization": "Bearer ya29.test-token",
        "x-goog-user-project": "gb-poc-373711",
    }
