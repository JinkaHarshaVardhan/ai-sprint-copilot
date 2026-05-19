from datetime import timedelta

STALE_PR_DAYS = 5

ALERT_OVERDUE_TASK = "OVERDUE_TASK"

ALERT_STALE_PR = "STALE_PR"

ALERT_INACTIVE_CONTRIBUTOR = "INACTIVE_CONTRIBUTOR"

RISK_LOW = "LOW"

RISK_MEDIUM = "MEDIUM"

RISK_HIGH = "HIGH"

STALE_PR_THRESHOLD = timedelta(
    days=STALE_PR_DAYS
)


def compute_risk_level(alert_count):

    if alert_count == 0:

        return RISK_LOW

    if alert_count <= 2:

        return RISK_MEDIUM

    return RISK_HIGH
