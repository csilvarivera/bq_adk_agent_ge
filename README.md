# BigQuery ADK Agent for Gemini Enterprise

This repository contains a robust, general-purpose BigQuery AI Agent built using the Google Agent Development Kit (ADK). It is specifically designed to be deployed to Vertex AI Agent Runtime and integrated with the Gemini Enterprise application.

## Key Features

- **Least Privilege & Controlled Execution:** Enforces that all BigQuery operations, metadata inspections, and queries are executed strictly against the designated compute project ID from configuration, preventing accidental resource usage across other cloud projects.
- **Gemini Enterprise OAuth Integration:** Seamlessly supports OAuth-based user authentication when invoked from Gemini Enterprise, ensuring that queries and data insights respect the end-user's IAM permissions.
- **Out-of-the-Box BigQuery Toolset:** Exposes a comprehensive suite of BigQuery tools, including `list_dataset_ids`, `list_table_ids`, `get_dataset_info`, `get_table_info`, `execute_sql`, `ask_data_insights`, and `get_job_info`.

## Project Structure

```
bq_adk_agent_ge/
├── bq_adk_agent_ge/
│   ├── __init__.py    # Package initialization
│   ├── agent.py       # Root agent definition and BigQueryToolset setup
│   └── prompts.py     # Robust analytical instructions and constraint enforcement
├── tests/             # Automated test suite (unit and integration)
├── deploy.py          # Deployment script for Vertex AI Agent Runtime
├── requirements.txt   # Python dependencies
├── .env               # Active environment variables configuration
└── .env.example       # Template for environment variables
```

## 1. Environment Variables Configuration

To configure the agent, copy `.env.example` to `.env` and populate the following variables:

| Variable | Example Value | Purpose |
|----------|--------------|---------|
| `GOOGLE_GENAI_USE_VERTEXAI` | `1` | Directs the Google Gen AI SDK to use Vertex AI instead of AI Studio. |
| `GOOGLE_CLOUD_PROJECT` | `my-gcp-project` | Primary GCP project ID for deployment and API execution. |
| `GOOGLE_CLOUD_LOCATION` | `global` | Location for Gemini API endpoint routing. |
| `VERTEX_LOCATION` | `us-central1` | Regional location where the Vertex AI Reasoning Engine is deployed. |
| `BQ_COMPUTE_PROJECT_ID` | `my-gcp-project` | Compute project ID strictly enforced for all BigQuery queries and billing. |
| `BQ_DATA_PROJECT_ID` | `my-gcp-project` | Target project ID where BigQuery datasets reside. |
| `BQ_DATASET_ID` | `samples` | Default BigQuery dataset to inspect. |
| `MODEL_STAGING_BUCKET` | `gs://my-bucket` | Cloud Storage bucket used by Vertex AI to stage deployment artifacts. |
| `BQ_LOCATION` | `us` | Multi-region location for BigQuery execution. |
| `AUTH_ID` | `bq-adk-ge-auth` | The Authorization Resource ID registered in Gemini Enterprise. Used to extract the user's OAuth token from `tool_context.state`. |
| `OAUTH_CLIENT` | `12345...apps.googleusercontent.com` | OAuth Client ID configured for Gemini Enterprise authentication. |
| `OAUTH_SECRET` | `GOCSPX-...` | OAuth Client Secret configured for Gemini Enterprise authentication. |

## 2. Running Locally with `uv`

You can run and test the agent locally using the `uv` package manager. When testing locally without an active Gemini Enterprise OAuth session, comment out `AUTH_ID` in `.env` to allow the agent to fall back to Application Default Credentials (ADC).

### Step-by-Step Local Execution:

1. **Install Dependencies:**
   Use `uv` to create an environment and install dependencies:
   ```bash
   uv venv
   source .venv/bin/activate
   uv pip install -r requirements.txt
   ```

2. **Run Interactive CLI Chat:**
   Launch the ADK terminal chat interface:
   ```bash
   uv run adk run bq_adk_agent_ge
   ```

3. **Run Local Web UI (Playground):**
   Launch the local ADK web development interface:
   ```bash
   uv run adk web bq_adk_agent_ge
   ```

## 3. Deployment to Agent Runtime

To deploy the agent as a Vertex AI Reasoning Engine in `us-central1` (while preserving `global` location for Gemini API calls), execute the deployment script:

```bash
python3 -m deploy
```

During deployment, the script automatically bundles the `bq_adk_agent_ge` package and injects the active environment variables into the remote runtime environment.

## 4. Deployment to Gemini Enterprise

Follow the instructions on Registering and Manage ADK Agents in Gemini Enterprise (https://docs.cloud.google.com/gemini/enterprise/docs/register-and-manage-an-adk-agent#register-an-adk-agent_)

CRUCIAL!! One setting up the Authorization Resource in Gemini Enterprise you must use the AUTH_ID defined in your .env file as the Authorization ID in the Authorization Config. Otherwise when the agent tries to access BigQuery the request will fail.

## Testing

The project includes automated tests to verify agent instantiation, prompt resolution, and deployment configuration. To run the tests:

```bash
pytest
```
