from fastapi import APIRouter

from agents.risk.risk_agent import (
    generate_risk
)

router = APIRouter(
    tags=["Risk"]
)


@router.post("/risk")
def create_risk():

    return generate_risk()
