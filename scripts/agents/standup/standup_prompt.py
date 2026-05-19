from scripts.agents.summary.summary_prompt import (
    STATE_IN_PROGRESS,
    STATE_TODO
)

STANDUP_TEMPLATE = """
Yesterday:
{yesterday}

Today:
{today}

Blockers:
{blockers}
"""

RULE_YESTERDAY = (
    "GitHub commit messages per contributor"
)

RULE_TODAY = (
    f"tasks with state {STATE_IN_PROGRESS} or {STATE_TODO}"
)

RULE_BLOCKERS = (
    "empty list initially"
)
