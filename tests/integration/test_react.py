from fastapi.testclient import TestClient

from scripts.backend.app import app

client = TestClient(app)


def _rule_answer(data):

    return data.get(
        "rule_answer",
        data["answer"]
    )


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

    rule_text = _rule_answer(data).lower()

    assert "completed" in rule_text
    assert "in progress" in rule_text
    assert "pending" in rule_text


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

    rule_text = _rule_answer(data)

    assert (
        "No risks detected" in rule_text
        or "risk" in rule_text.lower()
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

    rule_text = _rule_answer(data)

    assert "harshavardhaneros" in rule_text

    assert "Added addition operation" in rule_text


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

    rule_text = _rule_answer(data)

    assert "Dark theme support" in rule_text

    assert "Add calculator history feature" in rule_text

    assert "Add multiplication support" in rule_text

    assert "Implement addition operation" in rule_text
