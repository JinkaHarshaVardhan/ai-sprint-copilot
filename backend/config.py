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