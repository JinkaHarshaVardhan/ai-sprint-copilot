from fastapi import APIRouter

from backend.services.context_service import (
    get_sprint_context
)

router = APIRouter(
    tags=["Context"]
)


@router.get("/context")
def get_context():

    return get_sprint_context()
