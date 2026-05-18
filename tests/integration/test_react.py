from fastapi.testclient import TestClient

from backend.app import app

client = TestClient(app)


def test_react_sprint_status_live():

    response = client.post(
        "/react",
        json={
            "question": "What is sprint status?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "trace" in data
    assert "answer" in data

    actions = [
        step["action"]
        for step in data["trace"]
        if "action" in step
    ]

    assert "get_tasks" in actions
    assert "get_team_activity" in actions

    assert "completed" in data["answer"].lower()
    assert "in progress" in data["answer"].lower()
    assert "pending" in data["answer"].lower()


def test_react_risks_live():

    response = client.post(
        "/react",
        json={
            "question": "Any risks?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    actions = [
        step["action"]
        for step in data["trace"]
        if "action" in step
    ]

    assert "risk_engine" in actions

    assert (
        "No risks detected" in data["answer"]
        or "risk" in data["answer"].lower()
    )


def test_react_who_worked_live():

    response = client.post(
        "/react",
        json={
            "question": "Who worked yesterday?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    actions = [
        step["action"]
        for step in data["trace"]
        if "action" in step
    ]

    assert "get_commits" in actions

    assert "harshavardhaneros" in data["answer"]

    assert "Added addition operation" in data["answer"]


def test_react_tasks_remain_live():

    response = client.post(
        "/react",
        json={
            "question": "What tasks remain?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    actions = [
        step["action"]
        for step in data["trace"]
        if "action" in step
    ]

    assert "get_tasks" in actions

    assert "Dark theme support" in data["answer"]

    assert "Add calculator history feature" in data["answer"]

    assert "Add multiplication support" in data["answer"]

    assert "Implement addition operation" in data["answer"]
