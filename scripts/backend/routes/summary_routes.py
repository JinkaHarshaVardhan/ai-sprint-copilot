from fastapi import APIRouter, Query

from scripts.agents.summary.summary_agent import (
    generate_summary
)

from scripts.agents.summary.llm_summary import (
    enhance_summary
)

router = APIRouter(
    tags=["Summary"]
)


@router.post("/summary")
def create_summary(
    mode: str = Query(default="rule")
):

    rule_output = generate_summary()

    if mode == "llm":

        return enhance_summary(rule_output)

    return rule_output
