from fastapi import APIRouter

from scripts.backend.project_config.refresh_manager import get_refresh_manager
from scripts.backend.project_config.watch_env import start_env_watcher

router = APIRouter(tags=["Project"])


@router.get("/project")
def get_active_project():

    return get_refresh_manager().status()


@router.get("/project/events")
def get_project_events():

    return {
        "events": get_refresh_manager().get_events(),
    }


@router.post("/project/reload")
def reload_project_config():

    project = get_refresh_manager().reload()

    return {
        "project": project,
        "events": get_refresh_manager().get_events(),
    }


@router.post("/project/watch/start")
def start_project_watcher():

    watcher = start_env_watcher()

    return {
        "watching": True,
        "env_path": str(watcher._env_path),
    }
