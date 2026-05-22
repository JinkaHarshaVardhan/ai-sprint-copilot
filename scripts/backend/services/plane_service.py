from scripts.integrations.plane.plane_client import get_work_items
from scripts.backend.project_config.source_registry import get_source_registry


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

    binding = get_source_registry().plane_binding()

    workspace = binding.get("workspace")

    project_uuid = binding.get("project_uuid")

    if not all([workspace, project_uuid]):

        return []

    from scripts.backend.project_config.project_context import (
        get_project_context,
    )

    ctx = get_project_context()

    if not ctx.plane_api_key:

        return []

    data = get_work_items(
        workspace,
        project_uuid,
        params={
            "expand": "assignees,state",
            "per_page": 100,
        },
    )

    get_source_registry().touch_plane_sync()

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
                "sprint_state": _format_sprint_state(item),
                "project_uuid": project_uuid,
            }
        )

    return tasks
