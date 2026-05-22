from unittest.mock import MagicMock, patch

import pytest

from scripts.backend.project_config.dynamic_router import route_with_project
from scripts.backend.project_config.env_parser import EnvSettings
from scripts.backend.project_config.project_context import (
    ProjectContext,
    reset_project_context,
)
from scripts.backend.project_config.project_loader import build_project_context
from scripts.backend.project_config.source_registry import reset_source_registry
from scripts.backend.services import github_service


@pytest.fixture(autouse=True)
def reset_state():

    reset_project_context()

    reset_source_registry()

    yield

    reset_project_context()

    reset_source_registry()


def test_dynamic_router_github_blockers():

    ctx = ProjectContext(
        name="demo",
        repos=["org/a"],
        plane_uuid="u1",
        workspace="ws",
    )

    routed = route_with_project(
        "Show github blockers",
        ctx,
    )

    assert routed["route"] == "risk"

    assert routed["project_scope"] == "github"

    assert routed["repos"] == ["org/a"]


def test_dynamic_router_sprint_history():

    ctx = ProjectContext(
        name="demo",
        repos=["org/a"],
        plane_uuid="plane-uuid",
        workspace="ws",
    )

    routed = route_with_project(
        "What happened in this sprint?",
        ctx,
    )

    assert routed["route"] == "summary"

    assert routed["plane_uuid"] == "plane-uuid"


@patch("scripts.backend.services.github_service.get_repo")
def test_github_service_iterates_configured_repos(mock_get_repo):

    mock_repo = MagicMock()

    mock_repo.get_commits.return_value = []

    mock_get_repo.return_value = mock_repo

    settings = EnvSettings(
        github_token="token",
        github_repos=["org/one", "org/two"],
        sync_github=True,
    )

    build_project_context(settings)

    github_service.get_commits()

    assert mock_get_repo.call_count == 2

    called = [
        call.args[0]
        for call in mock_get_repo.call_args_list
    ]

    assert "org/one" in called

    assert "org/two" in called
