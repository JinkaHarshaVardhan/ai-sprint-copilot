import re
from datetime import date, datetime, timezone

from scripts.agents.summary.summary_agent import (
    build_context
)

from scripts.agents.summary.summary_prompt import (
    STATE_DONE
)

from scripts.agents.risk.risk_rules import (
    ALERT_OVERDUE_TASK,
    ALERT_STALE_PR,
    ALERT_INACTIVE_CONTRIBUTOR,
    STALE_PR_THRESHOLD,
    compute_risk_level
)

from scripts.integrations.github.github_client import (
    get_repo
)

from scripts.backend.config import (
    GITHUB_REPO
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


def _parse_deadline(deadline):

    if not deadline:

        return None

    if isinstance(deadline, datetime):

        return deadline.date()

    if isinstance(deadline, date):

        return deadline

    deadline_str = str(deadline)

    if "T" in deadline_str:

        return datetime.fromisoformat(
            deadline_str.replace("Z", "+00:00")
        ).date()

    return date.fromisoformat(
        deadline_str[:10]
    )


def _fetch_open_pull_requests():

    repo = get_repo(
        GITHUB_REPO
    )

    pulls = repo.get_pulls(
        state="open"
    )

    result = []

    for pr in pulls:

        result.append(
            {
                "title": pr.title,
                "state": pr.state,
                "created_at": pr.created_at
            }
        )

    return result


def _detect_overdue_tasks(tasks):

    alerts = []

    today = date.today()

    for task in tasks:

        if task.get("sprint_state") == STATE_DONE:

            continue

        deadline = _parse_deadline(
            task.get("deadline")
        )

        if deadline is None:

            continue

        if deadline < today:

            alerts.append(
                {
                    "type": ALERT_OVERDUE_TASK,
                    "message": "Task overdue",
                    "task": task["title"]
                }
            )

    return alerts


def _detect_stale_prs():

    alerts = []

    now = datetime.now(
        timezone.utc
    )

    for pr in _fetch_open_pull_requests():

        if pr["state"] != "open":

            continue

        created_at = pr["created_at"]

        if created_at.tzinfo is None:

            created_at = created_at.replace(
                tzinfo=timezone.utc
            )

        age = now - created_at

        if age > STALE_PR_THRESHOLD:

            alerts.append(
                {
                    "type": ALERT_STALE_PR,
                    "message": "PR inactive",
                    "pr": pr["title"]
                }
            )

    return alerts


def _detect_inactive_contributors(
    contributors,
    commits
):

    alerts = []

    active_logins = set()

    for commit in commits:

        active_logins.add(
            _extract_login(
                commit["author"]
            )
        )

    for contributor in contributors:

        name = contributor["name"]

        if name not in active_logins:

            alerts.append(
                {
                    "type": ALERT_INACTIVE_CONTRIBUTOR,
                    "developer": name
                }
            )

    return alerts


def generate_risk(context=None):

    if context is None:

        context = build_context()

    alerts = []

    alerts.extend(
        _detect_overdue_tasks(
            context["tasks"]
        )
    )

    alerts.extend(
        _detect_stale_prs()
    )

    alerts.extend(
        _detect_inactive_contributors(
            context["contributors"],
            context["commits"]
        )
    )

    return {
        "risk_level": compute_risk_level(
            len(alerts)
        ),
        "alerts": alerts
    }
