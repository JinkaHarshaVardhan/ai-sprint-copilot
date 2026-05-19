from unittest.mock import patch

from fastapi.testclient import TestClient

from scripts.backend.app import app

client = TestClient(app)


@patch("scripts.backend.routes.github_routes.get_commits")
@patch("scripts.backend.routes.github_routes.get_pull_requests")
@patch("scripts.backend.routes.github_routes.get_contributors")
def test_github_test_endpoint(
    mock_contributors,
    mock_pull_requests,
    mock_commits
):

    mock_commits.return_value = [
        {
            "message": "Test commit",
            "author": "dev1"
        }
    ]

    mock_pull_requests.return_value = [
        {
            "title": "Test PR",
            "state": "open"
        }
    ]

    mock_contributors.return_value = [
        {
            "name": "dev1"
        }
    ]

    response = client.get("/github/test")

    assert response.status_code == 200

    data = response.json()

    assert data["commits"][0]["message"] == "Test commit"
    assert data["pull_requests"][0]["title"] == "Test PR"
    assert data["contributors"][0]["name"] == "dev1"
