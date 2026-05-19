import pytest
from fastapi.testclient import TestClient

from scripts.backend.app import app
from scripts.integrations.llm.llm_client import (
    is_ollama_available
)

client = TestClient(app)

pytestmark = pytest.mark.skipif(
    not is_ollama_available(),
    reason="Ollama is not running"
)


def test_summary_llm_mode():

    response = client.post(
        "/summary?mode=llm"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["sprint_health"] in [
        "GOOD",
        "MODERATE",
        "AT_RISK"
    ]

    assert "completed_work" in data
    assert "narrative" in data
    assert "recommendations" in data
    assert "health_explanation" in data


def test_standup_llm_mode():

    response = client.post(
        "/standup?mode=llm"
    )

    assert response.status_code == 200

    data = response.json()

    assert "standups" in data
    assert isinstance(data["standups"], list)
    assert "narrative" in data
    assert "recommendations" in data


def test_risk_llm_mode():

    response = client.post(
        "/risk?mode=llm"
    )

    assert response.status_code == 200

    data = response.json()

    assert "risk_level" in data
    assert "alerts" in data
    assert "risk_explanation" in data
    assert "recommendations" in data


def test_react_llm_enhancement():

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
    assert "rule_answer" in data
    assert "narrative" in data
    assert "recommendations" in data
