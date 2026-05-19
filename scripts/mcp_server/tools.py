from scripts.backend.services.github_service import (
    get_commits as fetch_commits,
    get_pull_requests as fetch_pull_requests,
    get_contributors as fetch_contributors
)

from scripts.backend.services.plane_service import (
    get_tasks as fetch_tasks
)

from scripts.backend.services.merge_service import (
    merge_sprint_context
)


def tool_get_commits():

    return {
        "commits": fetch_commits()
    }


def tool_get_pull_requests():

    return {
        "pull_requests": fetch_pull_requests()
    }


def tool_get_tasks():

    return {
        "tasks": fetch_tasks()
    }


def tool_get_team_activity():

    merged = merge_sprint_context()

    contributors = fetch_contributors()

    developers = [
        contributor["name"]
        for contributor in contributors
    ]

    activity = list(merged["activity"])

    for task in merged["tasks"]:

        activity.append(
            {
                "type": "task",
                "title": task.get("title"),
                "assignee": task.get("assignee"),
                "deadline": task.get("deadline"),
                "sprint_state": task.get("sprint_state")
            }
        )

    return {
        "developers": developers,
        "activity": activity
    }


def register_tools(mcp):

    @mcp.tool
    def get_commits():

        """Fetch recent commits from the configured GitHub repository."""

        return tool_get_commits()

    @mcp.tool
    def get_pull_requests():

        """Fetch pull requests from the configured GitHub repository."""

        return tool_get_pull_requests()

    @mcp.tool
    def get_tasks():

        """Fetch sprint tasks from Plane."""

        return tool_get_tasks()

    @mcp.tool
    def get_team_activity():

        """Return team developers and activity from merged sprint context."""

        return tool_get_team_activity()
