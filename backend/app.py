from fastapi import FastAPI

from backend.routes.github_routes import router as github_router

app = FastAPI(
    title="AI Sprint Copilot"
)

app.include_router(
    github_router
)


@app.get("/")
def root():

    return {
        "message":
        "AI Sprint Copilot Running"
    }