from unittest.mock import patch

import pytest

from scripts.backend.project_config.env_parser import EnvSettings
from scripts.backend.project_config.project_context import reset_project_context
from scripts.backend.project_config.project_loader import build_project_context
from scripts.backend.project_config.source_registry import (
    get_source_registry,
    reset_source_registry,
)
from scripts.backend.services import plane_service


@pytest.fixture(autouse=True)
def reset_state():

    reset_project_context()

    reset_source_registry()

    yield

    reset_project_context()

    reset_source_registry()


@patch(
    "scripts.backend.services.plane_service.get_work_items",
    return_value={"results": [{"name": "Task 1", "assignees": [], "state": "Todo"}]},
)
def test_plane_uses_active_project_uuid(mock_work_items):

    settings = EnvSettings(
        plane_api_key="key",
        plane_workspace_id="my-workspace",
        plane_project_uuid="active-uuid-99",
        sync_plane=True,
    )

    build_project_context(settings)

    tasks = plane_service.get_tasks()

    mock_work_items.assert_called_once()

    args = mock_work_items.call_args[0]

    assert args[0] == "my-workspace"

    assert args[1] == "active-uuid-99"

    assert tasks[0]["project_uuid"] == "active-uuid-99"


@patch(
    "scripts.backend.services.plane_service.get_work_items",
    return_value={"results": []},
)
def test_plane_disabled_when_sync_off(mock_work_items):

    settings = EnvSettings(
        plane_api_key="key",
        plane_workspace_id="ws",
        plane_project_uuid="uuid",
        sync_plane=False,
    )

    build_project_context(settings)

    tasks = plane_service.get_tasks()

    mock_work_items.assert_not_called()

    assert tasks == []
