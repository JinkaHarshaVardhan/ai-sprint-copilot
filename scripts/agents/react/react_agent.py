import re

from scripts.agents.summary.summary_prompt import (
    STATE_DONE,
    STATE_IN_PROGRESS,
    STATE_TODO
)

from scripts.agents.react.react_prompt import (
    QUESTION_SPRINT_STATUS,
    QUESTION_RISKS,
    QUESTION_WHO_WORKED,
    QUESTION_TASKS_REMAIN,
    QUESTION_UNKNOWN,
    THOUGHT_SPRINT_STATUS,
    THOUGHT_RISKS,
    THOUGHT_WHO_WORKED,
    THOUGHT_TASKS_REMAIN
)

from scripts.agents.risk.risk_agent import (
    generate_risk
)

from scripts.mcp_server.tools import (
    tool_get_commits,
    tool_get_tasks,
    tool_get_team_activity
)


def _normalize_question(question):

    return question.lower().strip()


def classify_question(question):

    normalized = _normalize_question(question)

    if "risk" in normalized:

        return QUESTION_RISKS

    if (
        "worked yesterday" in normalized
        or "who worked" in normalized
    ):

        return QUESTION_WHO_WORKED

    if (
        "tasks remain" in normalized
        or "task remain" in normalized
        or "remaining task" in normalized
        or "what remains" in normalized
    ):

        return QUESTION_TASKS_REMAIN

    if "sprint status" in normalized:

        return QUESTION_SPRINT_STATUS

    return QUESTION_UNKNOWN


def _add_thought(trace, thought):

    trace.append(
        {
            "thought": thought
        }
    )


def _add_action(trace, action):

    trace.append(
        {
            "action": action
        }
    )


def _add_observation(trace, observation):

    trace.append(
        {
            "observation": observation
        }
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


def _tasks_by_state(tasks, state):

    return [
        task["title"]
        for task in tasks
        if task.get("sprint_state") == state
    ]


def _handle_sprint_status(trace):

    _add_thought(trace, THOUGHT_SPRINT_STATUS)

    _add_action(trace, "get_tasks")

    tasks_data = tool_get_tasks()

    tasks = tasks_data["tasks"]

    completed = _tasks_by_state(tasks, STATE_DONE)

    in_progress = _tasks_by_state(
        tasks,
        STATE_IN_PROGRESS
    )

    pending = _tasks_by_state(tasks, STATE_TODO)

    _add_observation(
        trace,
        (
            f"{len(completed)} done, "
            f"{len(in_progress)} in progress, "
            f"{len(pending)} pending"
        )
    )

    _add_action(trace, "get_team_activity")

    activity_data = tool_get_team_activity()

    _add_observation(
        trace,
        (
            f"{len(activity_data['developers'])} developers, "
            f"{len(activity_data['activity'])} activity items"
        )
    )

    health = "healthy" if len(completed) >= 1 else "needs attention"

    answer_parts = [
        f"Sprint {health}.",
        f"{len(completed)} completed task(s).",
        f"{len(in_progress)} task(s) in progress.",
        f"{len(pending)} task(s) pending."
    ]

    return " ".join(answer_parts)


def _handle_risks(trace):

    _add_thought(trace, THOUGHT_RISKS)

    _add_action(trace, "risk_engine")

    risk_data = generate_risk()

    risk_level = risk_data["risk_level"]

    alerts = risk_data["alerts"]

    _add_observation(
        trace,
        (
            f"risk_level={risk_level}, "
            f"alerts={len(alerts)}"
        )
    )

    if not alerts:

        return "No risks detected."

    alert_summary = ", ".join(
        alert["type"]
        for alert in alerts
    )

    return (
        f"{risk_level} risk detected "
        f"due to: {alert_summary}."
    )


def _handle_who_worked(trace):

    _add_thought(trace, THOUGHT_WHO_WORKED)

    _add_action(trace, "get_commits")

    commits_data = tool_get_commits()

    commits = commits_data["commits"]

    _add_observation(
        trace,
        f"{len(commits)} commits found"
    )

    if not commits:

        return "No commit activity found."

    by_developer = {}

    for commit in commits:

        developer = _extract_login(
            commit["author"]
        )

        by_developer.setdefault(
            developer,
            []
        ).append(commit["message"])

    lines = []

    for developer, messages in by_developer.items():

        lines.append(f"Developer: {developer}")

        lines.append("Work:")

        for message in messages:

            lines.append(message)

    return "\n".join(lines)


def _handle_tasks_remain(trace):

    _add_thought(trace, THOUGHT_TASKS_REMAIN)

    _add_action(trace, "get_tasks")

    tasks_data = tool_get_tasks()

    tasks = tasks_data["tasks"]

    remaining = _tasks_by_state(tasks, STATE_TODO)

    _add_observation(
        trace,
        f"{len(remaining)} Todo tasks"
    )

    if not remaining:

        return "No remaining tasks."

    return "\n".join(remaining)


def run_react(question):

    trace = []

    question_type = classify_question(question)

    if question_type == QUESTION_SPRINT_STATUS:

        answer = _handle_sprint_status(trace)

    elif question_type == QUESTION_RISKS:

        answer = _handle_risks(trace)

    elif question_type == QUESTION_WHO_WORKED:

        answer = _handle_who_worked(trace)

    elif question_type == QUESTION_TASKS_REMAIN:

        answer = _handle_tasks_remain(trace)

    else:

        _add_thought(
            trace,
            "Question not recognized."
        )

        answer = (
            "I can answer: sprint status, risks, "
            "who worked yesterday, or what tasks remain."
        )

    return {
        "trace": trace,
        "answer": answer
    }
