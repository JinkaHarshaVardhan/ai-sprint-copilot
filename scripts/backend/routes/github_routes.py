from fastapi import APIRouter
from scripts.backend.services.github_service import (
    get_commits,
    get_pull_requests,
    get_contributors
)

router = APIRouter(
    prefix="/github",
    tags=["GitHub"]
)


@router.get("/test")
def github_test():

    commits = get_commits()

    pull_requests = get_pull_requests()

    contributors = get_contributors()

    return {
        "commits": commits,
        "pull_requests": pull_requests,
        "contributors": contributors
    }