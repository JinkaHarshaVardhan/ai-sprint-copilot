import pytest

from scripts.backend.project_config.env_parser import EnvSettings
from scripts.backend.project_config.project_context import (
    ProjectContext,
    reset_project_context,
)
from scripts.backend.project_config.project_loader import build_project_context


@pytest.fixture(autouse=True)
def reset_context():

    reset_project_context()

    yield

    reset_project_context()


def test_build_project_context_from_settings():

    settings = EnvSettings(
        github_token="token",
        github_repos=["org/a", "org/b"],
        plane_api_key="plane-key",
        plane_workspace_id="workspace-1",
        plane_project_uuid="plane-uuid-1",
        project_name="Sprint Alpha",
        sync_github=True,
        sync_plane=True,
    )

    ctx = build_project_context(settings)

    assert ctx.name == "Sprint Alpha"

    assert ctx.repos == ["org/a", "org/b"]

    assert ctx.plane_uuid == "plane-uuid-1"

    assert ctx.workspace == "workspace-1"

    assert ctx.sync_state["github_configured"] is True

    assert ctx.sync_state["plane_configured"] is True

    assert "github" in ctx.cache


def test_project_context_to_dict():

    ctx = ProjectContext(
        name="test",
        repos=["a/b"],
        plane_uuid="u1",
        workspace="ws",
    )

    data = ctx.to_dict()

    assert data["repo_count"] == 1

    assert data["repos"] == ["a/b"]
