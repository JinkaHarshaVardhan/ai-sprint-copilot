from fastapi.testclient import TestClient

from scripts.backend.app import app

client = TestClient(app)


def test_risk_endpoint_live():

    response = client.post("/risk")

    assert response.status_code == 200

    data = response.json()

    assert data["risk_level"] in [
        "LOW",
        "MEDIUM",
        "HIGH"
    ]

    assert isinstance(data["alerts"], list)

    alert_count = len(data["alerts"])

    if alert_count == 0:

        assert data["risk_level"] == "LOW"

    elif alert_count <= 2:

        assert data["risk_level"] == "MEDIUM"

    else:

        assert data["risk_level"] == "HIGH"

    for alert in data["alerts"]:

        assert "type" in alert

        if alert["type"] == "OVERDUE_TASK":

            assert "task" in alert

        elif alert["type"] == "STALE_PR":

            assert "pr" in alert

        elif alert["type"] == "INACTIVE_CONTRIBUTOR":

            assert "developer" in alert
