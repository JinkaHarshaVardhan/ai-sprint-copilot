import pytest

from a2a.core.agent_registry import reset_agent_registry
from a2a.core.stream_manager import reset_stream_manager
from a2a.core.task_manager import reset_task_manager


@pytest.fixture(autouse=True)
def reset_a2a_runtime():

    reset_stream_manager()

    reset_task_manager()

    reset_agent_registry()

    yield

    reset_stream_manager()

    reset_task_manager()

    reset_agent_registry()
