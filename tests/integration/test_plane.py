from unittest.mock import patch

from fastapi.testclient import TestClient

from scripts.backend.app import app

client = TestClient(app)


@patch("scripts.backend.routes.plane_routes.get_tasks")
def test_plane_tasks_endpoint(mock_get_tasks):

    mock_get_tasks.return_value = [
        {
            "title": "Implement API",
            "assignee": "dev1",
            "deadline": "2026-05-20",
            "sprint_state": "In Progress"
        }
    ]

    response = client.get("/plane/tasks")

    assert response.status_code == 200

    data = response.json()

    assert len(data["tasks"]) == 1
    assert data["tasks"][0]["title"] == "Implement API"
    assert data["tasks"][0]["sprint_state"] == "In Progress"
