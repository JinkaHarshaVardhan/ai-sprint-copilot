from fastapi import APIRouter, Query

from scripts.agents.risk.risk_agent import (
    generate_risk
)

from scripts.agents.risk.llm_risk import (
    enhance_risk
)

router = APIRouter(
    tags=["Risk"]
)


@router.post("/risk")
def create_risk(
    mode: str = Query(default="rule")
):

    rule_output = generate_risk()

    if mode == "llm":

        return enhance_risk(rule_output)

    return rule_output
