from scripts.backend.services.github_service import (
    get_commits,
    get_pull_requests,
    get_contributors
)

from scripts.backend.services.plane_service import (
    get_tasks
)

from scripts.agents.summary.summary_prompt import (
    STATE_DONE,
    STATE_IN_PROGRESS,
    STATE_TODO,
    HEALTH_GOOD,
    HEALTH_MODERATE,
    HEALTH_AT_RISK
)


def build_context():

    return {
        "commits": get_commits(),
        "pull_requests": get_pull_requests(),
        "contributors": get_contributors(),
        "tasks": get_tasks()
    }


def _tasks_by_state(tasks, state):

    return [
        task["title"]
        for task in tasks
        if task.get("sprint_state") == state
    ]


def _compute_sprint_health(tasks):

    if not tasks:

        return HEALTH_AT_RISK

    completed_count = sum(
        1 for task in tasks
        if task.get("sprint_state") == STATE_DONE
    )

    if completed_count >= 1:

        return HEALTH_GOOD

    states = [
        task.get("sprint_state")
        for task in tasks
    ]

    if all(state == STATE_IN_PROGRESS for state in states):

        return HEALTH_MODERATE

    if all(state == STATE_TODO for state in states):

        return HEALTH_AT_RISK

    if any(state == STATE_IN_PROGRESS for state in states):

        return HEALTH_MODERATE

    return HEALTH_AT_RISK


def generate_summary(context=None):

    if context is None:

        context = build_context()

    tasks = context["tasks"]

    return {
        "sprint_health": _compute_sprint_health(tasks),
        "completed_work": _tasks_by_state(tasks, STATE_DONE),
        "in_progress_tasks": _tasks_by_state(
            tasks,
            STATE_IN_PROGRESS
        ),
        "pending_tasks": _tasks_by_state(tasks, STATE_TODO),
        "blockers": []
    }
