from __future__ import annotations

from typing import Any

from .metrics import metric_summary, ticket_rows


def diagnose(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Transparent local baseline for workflow diagnosis.

    DSPy optimization is deliberately separate. This baseline remains available
    when no model credential is configured and provides auditable evidence.
    """

    summary = metric_summary(events)
    rows = ticket_rows(events)
    recommendations: list[dict[str, Any]] = []

    slow_reviews = [
        row for row in rows if row.get("review_pickup_hours", 0) >= 8
    ]
    if slow_reviews:
        recommendations.append(
            {
                "id": "diag-review-queue",
                "severity": "high",
                "title": "Review pickup time is delaying delivery",
                "evidence": [
                    f"{row['ticket_key']}: {row['review_pickup_hours']}h before first review"
                    for row in slow_reviews
                ],
                "recommended_action": "Introduce a rotating review owner and a 4-hour review pickup SLO.",
                "metric_to_watch": "median_review_pickup_hours",
            }
        )

    blocked = [row for row in rows if row.get("blocked_hours", 0) >= 8]
    if blocked:
        recommendations.append(
            {
                "id": "diag-blocked-work",
                "severity": "medium",
                "title": "Blocked tickets are not being escalated quickly",
                "evidence": [
                    f"{row['ticket_key']}: {row['blocked_hours']} blocked hours" for row in blocked
                ],
                "recommended_action": "Create an automatic Jira escalation after 4 blocked hours.",
                "metric_to_watch": "blocked_hours",
            }
        )

    failing = [row for row in rows if row.get("pipeline_failures", 0) >= 2]
    if failing:
        recommendations.append(
            {
                "id": "diag-ci-retries",
                "severity": "medium",
                "title": "Repeated CI failures are consuming engineering time",
                "evidence": [
                    f"{row['ticket_key']}: {row['pipeline_failures']} failures, "
                    f"{row['wasted_ci_minutes']} CI minutes"
                    for row in failing
                ],
                "recommended_action": "Quarantine flaky jobs and assign an owner for the top repeated failures.",
                "metric_to_watch": "wasted_ci_minutes",
            }
        )

    if summary["unlinked_ticket_percentage"] > 0:
        recommendations.append(
            {
                "id": "diag-unlinked-work",
                "severity": "low",
                "title": "Some Jira work has no linked GitLab merge request",
                "evidence": [f"{summary['unlinked_ticket_percentage']}% of tickets are unlinked"],
                "recommended_action": "Validate Jira ticket keys in merge-request titles during CI.",
                "metric_to_watch": "unlinked_ticket_percentage",
            }
        )

    return recommendations

