from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from scripts.backend.project_config.refresh_manager import get_refresh_manager
from scripts.backend.project_config.watch_env import start_env_watcher
from scripts.backend.routes.github_routes import router as github_router
from scripts.backend.routes.context_routes import router as context_router
from scripts.backend.routes.plane_routes import router as plane_router
from scripts.backend.routes.summary_routes import router as summary_router
from scripts.backend.routes.standup_routes import router as standup_router
from scripts.backend.routes.risk_routes import router as risk_router
from scripts.backend.routes.react_routes import router as react_router
from scripts.backend.routes.chat_routes import router as chat_router
from scripts.backend.routes.memory_routes import router as memory_router
from scripts.backend.routes.a2a_routes import router as a2a_router
from scripts.backend.routes.project_routes import router as project_router
from scripts.backend.routes.graphrag_routes import router as graphrag_router


@asynccontextmanager
async def lifespan(app: FastAPI):

    get_refresh_manager().bootstrap()

    start_env_watcher(poll_seconds=2.0)

    yield


app = FastAPI(
    title="AI Sprint Copilot",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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

app.include_router(
    standup_router
)

app.include_router(
    risk_router
)

app.include_router(
    react_router
)

app.include_router(
    chat_router
)

app.include_router(
    memory_router
)

app.include_router(
    a2a_router
)

app.include_router(
    project_router
)

app.include_router(
    graphrag_router
)


@app.get("/")
def root():

    project = get_refresh_manager().status()

    return {
        "message":
        "AI Sprint Copilot A2A Edition Running",
        "a2a": True,
        "project": project.get("project", {}),
    }