from fastapi import APIRouter
from pydantic import BaseModel

from agents.react.react_agent import (
    run_react
)

router = APIRouter(
    tags=["ReAct"]
)


class ReactRequest(BaseModel):

    question: str


@router.post("/react")
def create_react(request: ReactRequest):

    return run_react(
        request.question
    )
