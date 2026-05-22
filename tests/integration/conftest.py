import pytest

from a2a.core.agent_registry import reset_agent_registry
from a2a.core.stream_manager import reset_stream_manager
from a2a.core.task_manager import reset_task_manager
from scripts.backend.project_config.project_context import reset_project_context
from scripts.backend.project_config.project_memory import reset_project_memory
from scripts.backend.project_config.source_registry import reset_source_registry


@pytest.fixture(autouse=True)
def reset_a2a_runtime():

    reset_stream_manager()

    reset_task_manager()

    reset_agent_registry()

    reset_project_context()

    reset_source_registry()

    reset_project_memory()

    yield

    reset_stream_manager()

    reset_task_manager()

    reset_agent_registry()

    reset_project_context()

    reset_source_registry()

    reset_project_memory()
