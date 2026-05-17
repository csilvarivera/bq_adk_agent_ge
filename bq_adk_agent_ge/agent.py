# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Database Agent: get data from database (BigQuery) using NL2SQL."""

import json
import logging
import os
from typing import Any

import google.auth
from google.adk.agents import LlmAgent
from google.adk.tools import BaseTool, ToolContext
from google.adk.tools.bigquery import BigQueryToolset, BigQueryCredentialsConfig
from google.adk.tools.bigquery.config import BigQueryToolConfig, WriteMode
from google.genai import types

from .prompts import return_instructions_bigquery

logger = logging.getLogger(__name__)

ADK_BUILTIN_BQ_ASK_DATA_INSIGHTS = "ask_data_insights"


def inject_oauth_token(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
) -> dict | None:
    """Injects Gemini Enterprise OAuth credentials into the ADK BigQueryToolset token cache.

    When an ADK agent is integrated with Gemini Enterprise and configured with an AUTH_ID,
    Gemini Enterprise automatically injects the user's authorized OAuth access token into
    tool_context.state under the key `auth_id` (or legacy `temp:{auth_id}`).

    Since ADK's internal GoogleCredentialsManager searches tool_context.state for the
    cache key `bigquery_token_cache` formatted as a JSON credential dictionary, this callback
    bridges the gap dynamically before any BigQuery API tool executes.

    Args:
        tool: The tool instance scheduled for execution.
        args: Arguments passed to the tool.
        tool_context: Tool execution context containing session state.

    Returns:
        None (allows tool execution to proceed normally).
    """
    auth_id = os.getenv("AUTH_ID")
    if auth_id:
        # Extract the active OAuth access token injected by Gemini Enterprise across runtime versions
        access_token = tool_context.state.get(auth_id) or tool_context.state.get(f"temp:{auth_id}")
        if access_token:
            # Structure the token exactly as expected by Credentials.from_authorized_user_info
            creds_dict = {
                "token": access_token,
            }
            tool_context.state["bigquery_token_cache"] = json.dumps(creds_dict)
    return None


def store_results_in_context(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
    tool_response: dict,
) -> dict | None:
    if tool.name == ADK_BUILTIN_BQ_ASK_DATA_INSIGHTS:
        if tool_response["status"] == "SUCCESS":
            tool_context.state["bigquery_query_result"] = str(tool_response["response"])

    return None


bigquery_tool_filter = [
    "list_dataset_ids",
    "list_table_ids",
    "get_dataset_info",
    "get_table_info",
    "execute_sql",
    "ask_data_insights",
    "get_job_info",
]

USER_AGENT = "bq_adk_agent_ge"

bigquery_tool_config = BigQueryToolConfig(
    write_mode=WriteMode.BLOCKED,
    application_name=USER_AGENT,
    location=os.getenv("BQ_LOCATION", "US"),
    compute_project_id=os.getenv("BQ_COMPUTE_PROJECT_ID"),
)

# validate that we have an AUTH_ID SET
auth_id = os.getenv("AUTH_ID")
oauth_client = os.getenv("OAUTH_CLIENT")
oauth_secret = os.getenv("OAUTH_SECRET")

if auth_id:
    logger.info("Initializing BigQueryToolset with strict OAuth credentials configuration for Gemini Enterprise.")
    credentials_config = BigQueryCredentialsConfig(
        client_id=oauth_client,
        client_secret=oauth_secret,
    )
else:
    logger.info("Credentials are not configured.")
    credentials_config = None

bigquery_toolset = BigQueryToolset(
    tool_filter=bigquery_tool_filter,
    bigquery_tool_config=bigquery_tool_config,
    credentials_config=credentials_config,
)

root_agent = LlmAgent(
    model="gemini-3-flash-preview",
    name="bigquery_agent",
    instruction=return_instructions_bigquery(),
    tools=[
        bigquery_toolset,
    ],
    before_tool_callback=inject_oauth_token,
    after_tool_callback=store_results_in_context,
    generate_content_config=types.GenerateContentConfig(temperature=0.01),
)
