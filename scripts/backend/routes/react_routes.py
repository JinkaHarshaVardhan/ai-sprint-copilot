from fastapi import APIRouter
from pydantic import BaseModel

from scripts.agents.react.react_agent import (
    run_react
)

from scripts.agents.react.llm_react import (
    enhance_react
)

router = APIRouter(
    tags=["ReAct"]
)


class ReactRequest(BaseModel):

    question: str


@router.post("/react")
def create_react(request: ReactRequest):

    rule_output = run_react(
        request.question
    )

    return enhance_react(rule_output)
