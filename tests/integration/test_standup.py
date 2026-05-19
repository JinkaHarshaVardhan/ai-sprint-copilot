from fastapi.testclient import TestClient

from scripts.backend.app import app

client = TestClient(app)


def test_standup_endpoint_live():

    response = client.post("/standup")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)

    assert len(data) >= 1

    developer_standup = data[0]

    assert developer_standup["developer"] == "harshavardhaneros"

    assert "Added addition operation" in developer_standup["yesterday"]

    assert isinstance(
        developer_standup["today"],
        list
    )

    assert developer_standup["blockers"] == []
