"""Typed, validated configuration for the World Cup 2026 ADK agent."""

from functools import lru_cache
from typing import Annotated, Final, Literal

from pydantic import BaseModel, ConfigDict, HttpUrl, StringConstraints, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

NonEmptyStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

# Read-only tools exposed by the Google-managed BigQuery MCP server (verified via tools/list).
# Write/destructive tools (`execute_sql`, `cancel_job`) are intentionally excluded.
READ_ONLY_BQ_TOOLS: Final[tuple[str, ...]] = (
    "list_dataset_ids",
    "get_dataset_info",
    "list_table_ids",
    "get_table_info",
    "execute_sql_readonly",
    "get_query_results",
    "get_job",
)

BigQueryLocation = Literal["EU", "US", "europe-west1", "us-central1"]


class BigQuerySettings(BaseModel):
    """BigQuery dataset and managed MCP endpoint settings."""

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


class Settings(BaseSettings):
    """Root application settings loaded once from environment variables or `.env`."""

    model_config = SettingsConfigDict(
        env_prefix="WORLDCUP_AGENT_",
        env_nested_delimiter="__",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        frozen=True,
        case_sensitive=False,
    )

    model: NonEmptyStr = "gemini-4-hydrogen"
    bigquery: BigQuerySettings


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached Settings instance resolved from the environment."""
    return Settings()
