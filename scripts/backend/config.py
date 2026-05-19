from dotenv import load_dotenv
import os

load_dotenv()

GITHUB_TOKEN = os.getenv(
    "GITHUB_TOKEN"
)

GITHUB_REPO = os.getenv(
    "GITHUB_REPO"
)

PLANE_API_KEY = os.getenv(
    "PLANE_API_KEY"
)

PLANE_WORKSPACE_SLUG = os.getenv(
    "PLANE_WORKSPACE_SLUG"
)

PLANE_PROJECT_ID = os.getenv(
    "PLANE_PROJECT_ID"
)

LLM_PROVIDER = os.getenv(
    "LLM_PROVIDER",
    "ollama"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen3:8b"
)

OLLAMA_HOST = os.getenv(
    "OLLAMA_HOST",
    "http://localhost:11434"
)