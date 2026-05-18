from fastapi import APIRouter

from agents.summary.summary_agent import (
    generate_summary
)

router = APIRouter(
    tags=["Summary"]
)


@router.post("/summary")
def create_summary():

    return generate_summary()
