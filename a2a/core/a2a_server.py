from typing import Any, Dict

from a2a.agents.handlers import run_agent_handler
from a2a.core.agent_registry import get_agent_registry
from a2a.core.a2a_client import A2AClient
from a2a.core.message import A2AMessage


class A2AServer:

    def __init__(self):

        self.registry = get_agent_registry()

        self.client = A2AClient()

    def get_well_known_card(self) -> Dict[str, Any]:

        return self.registry.supervisor_card()

    def get_agent_card(self, agent_id: str) -> Dict[str, Any]:

        return self.registry.get_card(agent_id)

    def list_agents(self):

        return self.registry.list_cards()

    def handle_send_message(
        self,
        agent_id: str,
        text: str,
        payload: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:

        message = A2AMessage.from_text(
            role="user",
            text=text,
        )

        return self.client.send_message(
            agent_id,
            message,
            payload=payload or {},
        )

    def execute_direct(
        self,
        agent_id: str,
        payload: Dict[str, Any],
    ) -> Dict[str, Any]:

        return run_agent_handler(agent_id, payload)
