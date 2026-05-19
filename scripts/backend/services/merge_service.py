from scripts.backend.services.github_service import (
    get_commits,
    get_pull_requests,
    get_contributors
)

from scripts.backend.services.plane_service import (
    get_tasks
)


def merge_sprint_context():

    commits = get_commits()

    pull_requests = get_pull_requests()

    contributors = get_contributors()

    tasks = get_tasks()

    developers = set()

    for contributor in contributors:

        developers.add(
            contributor["name"]
        )

    for task in tasks:

        assignee = task.get("assignee")

        if assignee:

            for name in assignee.split(", "):

                developers.add(name)

    activity = []

    for commit in commits:

        activity.append(
            {
                "type": "commit",
                "message": commit["message"],
                "author": commit["author"]
            }
        )

    return {
        "developers": sorted(developers),
        "activity": activity,
        "tasks": tasks,
        "pull_requests": pull_requests
    }
