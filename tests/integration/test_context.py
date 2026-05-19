from unittest.mock import patch

from fastapi.testclient import TestClient

from scripts.backend.app import app

client = TestClient(app)


@patch("scripts.backend.services.merge_service.get_tasks")
@patch("scripts.backend.services.merge_service.get_contributors")
@patch("scripts.backend.services.merge_service.get_pull_requests")
@patch("scripts.backend.services.merge_service.get_commits")
def test_context_merge_flow(
    mock_commits,
    mock_pull_requests,
    mock_contributors,
    mock_tasks
):

    mock_commits.return_value = [
        {
            "message": "Fix bug",
            "author": "dev1"
        }
    ]

    mock_pull_requests.return_value = [
        {
            "title": "PR-1",
            "state": "open"
        }
    ]

    mock_contributors.return_value = [
        {
            "name": "dev1"
        }
    ]

    mock_tasks.return_value = [
        {
            "title": "Task 1",
            "assignee": "dev2",
            "deadline": "2026-05-25",
            "sprint_state": "Todo"
        }
    ]

    response = client.get("/context")

    assert response.status_code == 200

    data = response.json()

    assert "dev1" in data["developers"]
    assert "dev2" in data["developers"]
    assert data["activity"][0]["type"] == "commit"
    assert data["tasks"][0]["title"] == "Task 1"
    assert data["pull_requests"][0]["title"] == "PR-1"
