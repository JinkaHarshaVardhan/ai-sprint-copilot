import re

from scripts.agents.summary.summary_agent import (
    build_context
)

from scripts.agents.summary.summary_prompt import (
    STATE_IN_PROGRESS,
    STATE_TODO
)


def _extract_login(author):

    author_str = str(author)

    match = re.search(
        r'login="([^"]+)"',
        author_str
    )

    if match:

        return match.group(1)

    return author_str


def _yesterday_for_developer(commits, developer):

    messages = []

    for commit in commits:

        if _extract_login(commit["author"]) == developer:

            messages.append(commit["message"])

    return messages


def _task_assigned_to(task, developer):

    assignee = task.get("assignee")

    if assignee is None:

        return True

    if assignee == developer:

        return True

    return developer in assignee.split(", ")


def _today_for_developer(tasks, developer):

    today_states = {
        STATE_IN_PROGRESS,
        STATE_TODO
    }

    titles = []

    for task in tasks:

        if task.get("sprint_state") not in today_states:

            continue

        if _task_assigned_to(task, developer):

            titles.append(task["title"])

    return titles


def generate_standup(context=None):

    if context is None:

        context = build_context()

    commits = context["commits"]

    contributors = context["contributors"]

    tasks = context["tasks"]

    standups = []

    for contributor in contributors:

        developer = contributor["name"]

        standups.append(
            {
                "developer": developer,
                "yesterday": _yesterday_for_developer(
                    commits,
                    developer
                ),
                "today": _today_for_developer(
                    tasks,
                    developer
                ),
                "blockers": []
            }
        )

    return standups
