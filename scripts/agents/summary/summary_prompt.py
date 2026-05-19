STATE_DONE = "Done"

STATE_IN_PROGRESS = "In Progress"

STATE_TODO = "Todo"

HEALTH_GOOD = "GOOD"

HEALTH_MODERATE = "MODERATE"

HEALTH_AT_RISK = "AT_RISK"

RULE_COMPLETED = (
    f"task state == {STATE_DONE}"
)

RULE_IN_PROGRESS = (
    f"task state == {STATE_IN_PROGRESS}"
)

RULE_PENDING = (
    f"task state == {STATE_TODO}"
)

RULE_HEALTH_GOOD = (
    ">= 1 completed task"
)

RULE_HEALTH_MODERATE = (
    "only In Progress tasks"
)

RULE_HEALTH_AT_RISK = (
    "all Todo tasks"
)

SUMMARY_TEMPLATE = """
Sprint Health: {sprint_health}

Completed:
{completed_work}

In Progress:
{in_progress_tasks}

Pending:
{pending_tasks}

Blockers:
{blockers}
"""
