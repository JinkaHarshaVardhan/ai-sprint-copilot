from fastapi import APIRouter, Query
from pydantic import BaseModel

from scripts.agents.chat.chat_agent import handle_chat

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

    return handle_chat(
        request.message,
        mode=mode
    )
