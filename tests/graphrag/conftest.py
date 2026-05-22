import pytest

from graphrag.builder.graph_store import reset_graph_store


@pytest.fixture(autouse=True)
def reset_graph():

    reset_graph_store()

    yield

    reset_graph_store()


@pytest.fixture
def sample_sources():

    return {
        "project_name": "demo-sprint",
        "repos": ["org/calculator-demo"],
        "commits": [
            {
                "message": "Fix divide bug",
                "author": "harshavardhaneros",
                "repo": "org/calculator-demo",
            }
        ],
        "pull_requests": [
            {
                "title": "Add feature",
                "state": "open",
                "repo": "org/calculator-demo",
            }
        ],
        "contributors": [{"name": "harshavardhaneros"}],
        "tasks": [
            {
                "title": "Implement addition operation",
                "assignee": "harshavardhaneros",
                "sprint_state": "Todo",
            }
        ],
        "alerts": [
            {
                "type": "OVERDUE_TASK",
                "message": "Task overdue",
                "task": "Implement addition operation",
            }
        ],
        "memory_history": [
            {
                "message": "What is sprint status?",
                "intent": "summary",
            }
        ],
    }
