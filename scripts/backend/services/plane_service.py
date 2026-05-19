from scripts.integrations.plane.plane_client import (
    get_work_items
)

from scripts.backend.config import (
    PLANE_API_KEY,
    PLANE_WORKSPACE_SLUG,
    PLANE_PROJECT_ID
)


def _format_assignee(assignee):

    if isinstance(assignee, dict):

        return (
            assignee.get("display_name")
            or assignee.get("email")
            or assignee.get("id")
        )

    return str(assignee)


def _format_assignees(assignees):

    if not assignees:

        return None

    names = [
        _format_assignee(assignee)
        for assignee in assignees
    ]

    return ", ".join(names)


def _format_deadline(item):

    return (
        item.get("target_date")
        or item.get("due_date")
    )


def _format_sprint_state(item):

    state = item.get("state")

    if isinstance(state, dict):

        return state.get("name")

    return state


def get_tasks():

    if not all([
        PLANE_API_KEY,
        PLANE_WORKSPACE_SLUG,
        PLANE_PROJECT_ID
    ]):

        return []

    data = get_work_items(
        PLANE_WORKSPACE_SLUG,
        PLANE_PROJECT_ID,
        params={
            "expand": "assignees,state",
            "per_page": 100
        }
    )

    results = data.get("results", [])

    tasks = []

    for item in results:

        tasks.append(
            {
                "title": item.get("name"),
                "assignee": _format_assignees(
                    item.get("assignees")
                ),
                "deadline": _format_deadline(item),
                "sprint_state": _format_sprint_state(item)
            }
        )

    return tasks
