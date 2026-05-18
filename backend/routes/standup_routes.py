from fastapi import APIRouter, Query

from agents.standup.standup_agent import (
    generate_standup
)

from agents.standup.llm_standup import (
    enhance_standup
)

router = APIRouter(
    tags=["Standup"]
)


@router.post("/standup")
def create_standup(
    mode: str = Query(default="rule")
):

    rule_output = generate_standup()

    if mode == "llm":

        return enhance_standup(rule_output)

    return rule_output
