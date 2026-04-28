import os
import logging
import vertexai
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

def initialize_vertexai() -> None:
    """Initialize the Vertex AI SDK using environment variables.

    Reads GCP_PROJECT_ID, GCP_REGION, and VERTEX_AI_API_KEY from the .env file.
    The API key is set as the GOOGLE_API_KEY environment variable which the
    google-cloud-aiplatform SDK picks up automatically.
    """
    project_id = os.environ.get("GCP_PROJECT_ID")
    region = os.environ.get("GCP_REGION", "us-central1")
    api_key = os.environ.get("VERTEX_AI_API_KEY")

    if not project_id:
        logger.warning("GCP_PROJECT_ID not set. Vertex AI may not initialize correctly.")

    if api_key:
        # The google-generativeai / vertexai SDK picks this up automatically
        os.environ["GOOGLE_API_KEY"] = api_key
        logger.info("Vertex AI API key loaded from environment.")
    else:
        logger.warning("VERTEX_AI_API_KEY not set. Falling back to Application Default Credentials.")

    try:
        vertexai.init(project=project_id, location=region)
        logger.info(f"Vertex AI initialized — project={project_id}, region={region}")
    except Exception as e:
        logger.exception(f"Failed to initialize Vertex AI: {e}")


# Initialize once at import time so all routers share the same configured client
initialize_vertexai()
