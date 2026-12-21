"""Helper utilities for connecting to the Google-managed BigQuery MCP server."""

from collections.abc import Callable
from typing import Final, Protocol, cast

import google.auth
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from google.auth.transport.requests import Request

from app.settings import READ_ONLY_BQ_TOOLS, BigQuerySettings

CLOUD_PLATFORM_SCOPES: Final[tuple[str, ...]] = (
    "https://www.googleapis.com/auth/cloud-platform",
)


class _RefreshableCredentials(Protocol):
    """Minimal protocol for Google Auth credentials used by the header provider."""

    valid: bool
    token: str | None

    def refresh(self, request: object) -> None: ...


def build_mcp_headers(*, access_token: str, project_id: str) -> dict[str, str]:
    """Build HTTP headers required by the Google-managed BigQuery MCP server."""
    return {
        "Authorization": f"Bearer {access_token}",
        "x-goog-user-project": project_id,
    }


def make_adc_header_provider(
    project_id: str,
) -> Callable[[object], dict[str, str]]:
    """Create a per-call header provider lazily resolving and refreshing ADC credentials."""
    credentials: _RefreshableCredentials | None = None
    request = Request()

    def _provider(_readonly_context: object) -> dict[str, str]:
        nonlocal credentials
        if credentials is None:
            raw_creds, _ = google.auth.default(scopes=list(CLOUD_PLATFORM_SCOPES))
            credentials = cast("_RefreshableCredentials", raw_creds)
        if not credentials.valid or not credentials.token:
            credentials.refresh(request)
        token = credentials.token
        if not token:
            raise RuntimeError("Failed to obtain a Google Cloud access token from ADC.")
        return build_mcp_headers(access_token=token, project_id=project_id)

    return _provider


def build_bigquery_mcp_toolset(bq_settings: BigQuerySettings) -> McpToolset:
    """Build a read-only BigQuery McpToolset without a tool-name prefix."""
    return McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=str(bq_settings.mcp_url),
        ),
        header_provider=make_adc_header_provider(bq_settings.project_id),
        tool_filter=list(READ_ONLY_BQ_TOOLS),
    )
