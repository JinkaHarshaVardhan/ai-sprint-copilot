from fastapi import APIRouter, Query
from pydantic import BaseModel

from workflow.langgraph.graph_builder import run_chat_graph

router = APIRouter(
    tags=["Chat"]
)


class ChatRequest(BaseModel):

    message: str


@router.post("/chat")
def create_chat(
    request: ChatRequest,
    mode: str = Query(default="llm")
):

    return run_chat_graph(
        request.message,
        mode=mode
    )
