from fastapi import APIRouter, Query
from pydantic import BaseModel

from scripts.memory.memory_manager import get_memory_manager
from workflow.langgraph.graph_builder import run_chat_graph

router = APIRouter(
    tags=["Memory"]
)


class MemoryRequest(BaseModel):

    message: str


@router.post("/memory")
def store_memory(
    request: MemoryRequest,
    mode: str = Query(default="llm")
):

    result = run_chat_graph(
        request.message,
        mode=mode
    )

    return {
        "stored": True,
        **result
    }


@router.get("/memory/history")
def get_memory_history():

    manager = get_memory_manager()

    return manager.get_history_messages()


@router.delete("/memory/clear")
def clear_memory():

    manager = get_memory_manager()

    manager.clear()

    return {
        "cleared": True,
        "count": manager.count()
    }
