import requests

from scripts.backend.config import (
    PLANE_API_KEY
)

BASE_URL = "https://api.plane.so/api/v1"


def get_headers():

    return {
        "X-API-Key": PLANE_API_KEY
    }


def get_work_items(
    workspace_slug,
    project_id,
    params=None
):

    url = (
        f"{BASE_URL}/workspaces/"
        f"{workspace_slug}/projects/"
        f"{project_id}/work-items/"
    )

    response = requests.get(
        url,
        headers=get_headers(),
        params=params
    )

    response.raise_for_status()

    return response.json()
