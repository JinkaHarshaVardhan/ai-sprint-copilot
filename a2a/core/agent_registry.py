import json
from pathlib import Path
from typing import Any, Dict, List, Optional

CARDS_DIR = Path(__file__).resolve().parents[1] / "cards"

CARD_FILES = {
    "router": "router_card.json",
    "summary": "summary_card.json",
    "risk": "risk_card.json",
    "standup": "standup_card.json",
    "react": "react_card.json",
    "memory": "memory_card.json",
    "github": "github_card.json",
    "plane": "plane_card.json",
    "merge": "merge_card.json",
    "graph": "graph_card.json",
}


class AgentRegistry:

    def __init__(self, cards_dir: Optional[Path] = None):

        self._cards_dir = cards_dir or CARDS_DIR

        self._cards: Dict[str, Dict[str, Any]] = {}

        self._load_cards()

    def _load_cards(self):

        for agent_id, filename in CARD_FILES.items():

            path = self._cards_dir / filename

            if path.exists():

                self._cards[agent_id] = json.loads(
                    path.read_text(encoding="utf-8")
                )

    def get_card(self, agent_id: str) -> Dict[str, Any]:

        card = self._cards.get(agent_id)

        if card is None:

            raise KeyError(f"Agent card not found: {agent_id}")

        return card

    def list_cards(self) -> List[Dict[str, Any]]:

        project_meta = self._project_metadata()

        return [
            {
                "agentId": agent_id,
                **card,
                **project_meta,
                "status": self._agent_status(agent_id),
            }
            for agent_id, card in self._cards.items()
        ]

    def _project_metadata(self) -> Dict[str, Any]:

        try:

            from scripts.backend.project_config.project_context import (
                get_project_context,
            )

            ctx = get_project_context()

            return {
                "projectName": ctx.name,
                "activeRepos": list(ctx.repos),
                "planeUuid": ctx.plane_uuid,
            }

        except Exception:

            return {
                "projectName": "",
                "activeRepos": [],
                "planeUuid": "",
            }

    def _agent_status(self, agent_id: str) -> str:

        meta = self._project_metadata()

        if agent_id == "github":

            return "online" if meta.get("activeRepos") else "idle"

        if agent_id == "plane":

            return "online" if meta.get("planeUuid") else "idle"

        return "online"

    def supervisor_card(self) -> Dict[str, Any]:

        meta = self._project_metadata()

        return {
            "name": f"AI Sprint Copilot — {meta.get('projectName') or 'A2A Edition'}",
            "description": (
                "Multi-agent sprint intelligence supervisor "
                "with LangGraph orchestration and LangChain merge."
            ),
            "url": "http://127.0.0.1:8000",
            "version": "1.0.0",
            "protocolVersion": "0.2",
            "capabilities": {
                "streaming": True,
                "pushNotifications": False,
            },
            "skills": [
                {
                    "id": "sprint-copilot",
                    "name": "Sprint Copilot",
                    "description": "Orchestrates summary, risk, standup, react, and merge agents",
                    "tags": ["supervisor", "a2a"],
                }
            ],
            "projectName": meta.get("projectName"),
            "activeRepos": meta.get("activeRepos"),
            "planeUuid": meta.get("planeUuid"),
            "subAgents": list(self._cards.keys()),
            "agents": self.list_cards(),
            "defaultInputModes": ["text"],
            "defaultOutputModes": ["text", "application/json"],
        }

    def agent_ids(self) -> List[str]:

        return list(self._cards.keys())


_registry: Optional[AgentRegistry] = None


def get_agent_registry() -> AgentRegistry:

    global _registry

    if _registry is None:

        _registry = AgentRegistry()

    return _registry


def reset_agent_registry():

    global _registry

    _registry = None
