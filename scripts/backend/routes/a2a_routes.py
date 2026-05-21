from typing import Any, Dict, Optional

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from a2a.core.a2a_server import A2AServer
from a2a.core.stream_manager import get_stream_manager

router = APIRouter(tags=["A2A"])

_server = A2AServer()


class SendMessageRequest(BaseModel):

    message: str

    payload: Optional[Dict[str, Any]] = None


@router.get("/.well-known/agent-card.json")
def well_known_agent_card():

    return _server.get_well_known_card()


@router.get("/a2a/agents")
def list_a2a_agents():

    return {
        "agents": _server.list_agents(),
    }


@router.get("/a2a/agents/{agent_id}/card")
def get_agent_card(agent_id: str):

    return _server.get_agent_card(agent_id)


@router.post("/a2a/agents/{agent_id}/send")
def send_message_to_agent(
    agent_id: str,
    request: SendMessageRequest,
    mode: str = Query(default="llm"),
):

    payload = dict(request.payload or {})

    payload["mode"] = mode

    return _server.handle_send_message(
        agent_id,
        request.message,
        payload=payload,
    )


@router.get("/a2a/observability")
def get_observability():

    stream = get_stream_manager()

    return stream.observability()
