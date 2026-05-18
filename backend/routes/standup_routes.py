from fastapi import APIRouter

from agents.standup.standup_agent import (
    generate_standup
)

router = APIRouter(
    tags=["Standup"]
)


@router.post("/standup")
def create_standup():

    return generate_standup()
