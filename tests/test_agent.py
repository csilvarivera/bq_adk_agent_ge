import os
import pytest
from unittest.mock import patch

# Import project components
from bq_adk_agent_ge import agent
from bq_adk_agent_ge.prompts import return_instructions_bigquery


def test_prompt_instructions():
    """Test that instructions include key analytical guidelines."""
    instructions = return_instructions_bigquery()
    assert "general-purpose BigQuery data expert" in instructions
    assert "ask_data_insights" in instructions
    assert "execute_sql" in instructions


def test_agent_instantiation():
    """Test that root_agent is configured with the correct model and tools."""
    assert agent.root_agent.name == "bigquery_agent"
    assert agent.root_agent.model == "gemini-3-flash-preview"
    assert len(agent.root_agent.tools) == 1
    
    # Verify BigQueryToolset configuration
    toolset = agent.root_agent.tools[0]
    assert toolset.tool_filter == [
        "list_dataset_ids",
        "list_table_ids",
        "get_dataset_info",
        "get_table_info",
        "execute_sql",
        "ask_data_insights",
        "get_job_info",
    ]


def test_deploy_script_constants():
    """Test that deploy script constants resolve correctly."""
    import deploy
    assert deploy.PROJECT_ID == os.getenv("GOOGLE_CLOUD_PROJECT")
    
    # Check if extra_packages strings are directly in co_consts or in a tuple
    consts = deploy.deploy_agent.__code__.co_consts
    assert any("bq_adk_agent_ge/agent.py" in c for c in consts if isinstance(c, (tuple, str)))
    assert any("bq_adk_agent_ge/prompts.py" in c for c in consts if isinstance(c, (tuple, str)))
