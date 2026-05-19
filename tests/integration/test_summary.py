from fastapi.testclient import TestClient

from scripts.backend.app import app

client = TestClient(app)


def test_summary_endpoint_live():

    response = client.post("/summary")

    assert response.status_code == 200

    data = response.json()

    assert data["sprint_health"] == "GOOD"

    assert "Fix divide by zero bug" in data["completed_work"]

    assert "Implement subtraction operation" in data["in_progress_tasks"]

    assert "Dark theme support" in data["pending_tasks"]

    assert "Add calculator history feature" in data["pending_tasks"]

    assert "Add multiplication support" in data["pending_tasks"]

    assert "Implement addition operation" in data["pending_tasks"]

    assert data["blockers"] == []
