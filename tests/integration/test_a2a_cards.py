import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from a2a.core.agent_registry import AgentRegistry, CARD_FILES
from scripts.backend.app import app

client = TestClient(app)

CARDS_DIR = Path(__file__).resolve().parents[2] / "a2a" / "cards"


def test_all_agent_card_files_exist():

    for agent_id, filename in CARD_FILES.items():

        path = CARDS_DIR / filename

        assert path.exists(), f"Missing card for {agent_id}: {filename}"


def test_agent_cards_have_required_fields():

    registry = AgentRegistry()

    for agent_id in registry.agent_ids():

        card = registry.get_card(agent_id)

        assert card["name"]

        assert card["url"]

        assert "capabilities" in card

        assert card["capabilities"]["streaming"] is True

        assert card["skills"]

        assert len(card["skills"]) >= 1


def test_well_known_agent_card_endpoint():

    response = client.get("/.well-known/agent-card.json")

    assert response.status_code == 200

    data = response.json()

    assert "AI Sprint Copilot" in data["name"]

    assert data.get("projectName") or data.get("activeRepos") is not None

    assert data["capabilities"]["streaming"] is True

    assert "skills" in data

    assert len(data["skills"]) >= 1

    assert data["url"]

    assert "subAgents" in data

    assert len(data["subAgents"]) == len(CARD_FILES)


def test_list_and_get_agent_cards_api():

    list_response = client.get("/a2a/agents")

    assert list_response.status_code == 200

    agents = list_response.json()["agents"]

    assert len(agents) == len(CARD_FILES)

    card_response = client.get("/a2a/agents/summary/card")

    assert card_response.status_code == 200

    card = card_response.json()

    assert card["name"] == "Summary Agent"

    assert card["url"].endswith("/a2a/agents/summary")


def test_unknown_agent_card_returns_error():

    with pytest.raises(KeyError):

        AgentRegistry().get_card("nonexistent")
