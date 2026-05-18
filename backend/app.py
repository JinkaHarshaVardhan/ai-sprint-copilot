from fastapi import FastAPI

from backend.routes.github_routes import router as github_router
from backend.routes.context_routes import router as context_router
from backend.routes.plane_routes import router as plane_router
from backend.routes.summary_routes import router as summary_router

app = FastAPI(
    title="AI Sprint Copilot"
)

app.include_router(
    github_router
)

app.include_router(
    context_router
)

app.include_router(
    plane_router
)

app.include_router(
    summary_router
)


@app.get("/")
def root():

    return {
        "message":
        "AI Sprint Copilot Running"
    }