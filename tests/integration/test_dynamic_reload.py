import pytest

from scripts.backend.project_config.env_parser import EnvSettings
from scripts.backend.project_config.project_context import reset_project_context
from scripts.backend.project_config.refresh_manager import (
    ProjectEventType,
    get_refresh_manager,
)


@pytest.fixture(autouse=True)
def reset_runtime():

    reset_project_context()

    manager = get_refresh_manager()

    manager.clear_events()

    manager._last_fingerprint = None

    yield

    reset_project_context()

    manager.clear_events()


def test_reload_emits_project_events():

    manager = get_refresh_manager()

    first = EnvSettings(
        project_name="alpha",
        github_repos=["org/a"],
        plane_workspace_id="ws1",
        plane_project_uuid="uuid-1",
    )

    manager.reload(first)

    second = EnvSettings(
        project_name="beta",
        github_repos=["org/b", "org/c"],
        plane_workspace_id="ws2",
        plane_project_uuid="uuid-2",
    )

    project = manager.reload(second)

    types = [e["type"] for e in manager.get_events()]

    assert ProjectEventType.PROJECT_CHANGED in types

    assert ProjectEventType.REPO_UPDATED in types

    assert ProjectEventType.PLANE_UPDATED in types

    assert ProjectEventType.MEMORY_REBUILT in types

    assert ProjectEventType.GRAPH_REFRESHED in types

    assert project["name"] == "beta"

    assert len(project["repos"]) == 2


def test_reload_without_manual_restart():

    manager = get_refresh_manager()

    env = EnvSettings(
        project_name="gamma",
        github_repos=["org/x"],
        plane_workspace_id="ws",
        plane_project_uuid="id",
    )

    result = manager.reload(env)

    assert result["name"] == "gamma"

    assert manager._last_refresh is not None
