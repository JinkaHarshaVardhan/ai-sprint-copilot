from fastapi import APIRouter

from backend.services.plane_service import (
    get_tasks
)

router = APIRouter(
    prefix="/plane",
    tags=["Plane"]
)


@router.get("/tasks")
def plane_tasks():

    return {
        "tasks": get_tasks()
    }
