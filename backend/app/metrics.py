from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from statistics import median
from typing import Any, Iterable


def parse_ts(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def hours_between(start: str, end: str) -> float:
    return round((parse_ts(end) - parse_ts(start)).total_seconds() / 3600, 2)


def _median(values: Iterable[float]) -> float:
    collected = list(values)
    return round(float(median(collected)), 2) if collected else 0.0


def ticket_rows(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    tickets: dict[str, dict[str, Any]] = defaultdict(dict)
    for event in sorted(events, key=lambda item: item["occurred_at"]):
        key = event["ticket_key"]
        row = tickets[key]
        row.setdefault("ticket_key", key)
        row.setdefault("team", event["team"])
        row.setdefault("sprint", event["sprint"])
        row.setdefault("created_at", event["occurred_at"])
        event_type = event["event_type"]
        if event_type == "ticket_created":
            row["created_at"] = event["occurred_at"]
        elif event_type == "work_started":
            row["work_started_at"] = event["occurred_at"]
        elif event_type == "blocked":
            row["blocked_at"] = event["occurred_at"]
        elif event_type == "unblocked" and row.get("blocked_at"):
            row["blocked_hours"] = row.get("blocked_hours", 0.0) + hours_between(
                row["blocked_at"], event["occurred_at"]
            )
            row.pop("blocked_at", None)
        elif event_type == "merge_request_opened":
            row["mr_opened_at"] = event["occurred_at"]
            row["merge_request"] = event.get("merge_request")
        elif event_type == "review_started":
            row["review_started_at"] = event["occurred_at"]
        elif event_type == "merged":
            row["merged_at"] = event["occurred_at"]
        elif event_type == "deployed":
            row["deployed_at"] = event["occurred_at"]
        elif event_type == "pipeline_failed":
            row["pipeline_failures"] = row.get("pipeline_failures", 0) + 1
            row["wasted_ci_minutes"] = row.get("wasted_ci_minutes", 0) + float(
                event.get("duration_minutes", 0)
            )

    result: list[dict[str, Any]] = []
    for row in tickets.values():
        row.setdefault("blocked_hours", 0.0)
        row.setdefault("pipeline_failures", 0)
        row.setdefault("wasted_ci_minutes", 0.0)
        if row.get("created_at") and row.get("deployed_at"):
            row["cycle_time_hours"] = hours_between(row["created_at"], row["deployed_at"])
        if row.get("mr_opened_at") and row.get("review_started_at"):
            row["review_pickup_hours"] = hours_between(
                row["mr_opened_at"], row["review_started_at"]
            )
        if row.get("review_started_at") and row.get("merged_at"):
            row["review_duration_hours"] = hours_between(
                row["review_started_at"], row["merged_at"]
            )
        row["linked_merge_request"] = bool(row.get("merge_request"))
        result.append(row)
    return sorted(result, key=lambda item: item["ticket_key"])


def metric_summary(events: list[dict[str, Any]]) -> dict[str, Any]:
    rows = ticket_rows(events)
    deployed = [row for row in rows if "cycle_time_hours" in row]
    pipelines = [event for event in events if event["event_type"].startswith("pipeline_")]
    failed_pipelines = [event for event in pipelines if event["event_type"] == "pipeline_failed"]
    unlinked = [row for row in rows if not row["linked_merge_request"]]
    return {
        "ticket_count": len(rows),
        "deployed_ticket_count": len(deployed),
        "median_cycle_time_hours": _median(row["cycle_time_hours"] for row in deployed),
        "median_review_pickup_hours": _median(
            row["review_pickup_hours"] for row in rows if "review_pickup_hours" in row
        ),
        "median_review_duration_hours": _median(
            row["review_duration_hours"] for row in rows if "review_duration_hours" in row
        ),
        "blocked_hours": round(sum(row["blocked_hours"] for row in rows), 2),
        "pipeline_failure_rate": round(len(failed_pipelines) / len(pipelines), 3)
        if pipelines
        else 0.0,
        "wasted_ci_minutes": round(sum(row["wasted_ci_minutes"] for row in rows), 2),
        "unlinked_ticket_percentage": round(100 * len(unlinked) / len(rows), 1) if rows else 0.0,
        "deployment_frequency": len(deployed),
    }


def roi_summary(events: list[dict[str, Any]], hourly_cost: float) -> dict[str, Any]:
    rows = ticket_rows(events)
    by_sprint: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_sprint[row["sprint"]].append(row)

    def sprint_stats(sprint: str) -> dict[str, Any]:
        sprint_rows = by_sprint.get(sprint, [])
        cycle_times = [row["cycle_time_hours"] for row in sprint_rows if "cycle_time_hours" in row]
        return {
            "sprint": sprint,
            "median_cycle_time_hours": _median(cycle_times),
            "blocked_hours": round(sum(row["blocked_hours"] for row in sprint_rows), 2),
            "review_wait_hours": round(
                sum(row.get("review_pickup_hours", 0.0) for row in sprint_rows), 2
            ),
            "wasted_ci_minutes": round(
                sum(row.get("wasted_ci_minutes", 0.0) for row in sprint_rows), 2
            ),
        }

    baseline = sprint_stats("baseline")
    current = sprint_stats("current")
    review_hours_saved = max(0.0, baseline["review_wait_hours"] - current["review_wait_hours"])
    blocked_hours_saved = max(0.0, baseline["blocked_hours"] - current["blocked_hours"])
    ci_hours_saved = max(
        0.0, (baseline["wasted_ci_minutes"] - current["wasted_ci_minutes"]) / 60
    )
    engineering_hours_saved = round(review_hours_saved + blocked_hours_saved + ci_hours_saved, 2)
    return {
        "baseline": baseline,
        "current": current,
        "assumptions": {
            "hourly_engineering_cost_usd": hourly_cost,
            "calculation": "review wait saved + blocked time saved + CI retry time saved",
            "warning": "This is an estimate, not a financial guarantee. Replace bootstrap values with operational data.",
        },
        "estimated_engineering_hours_saved": engineering_hours_saved,
        "estimated_savings_usd": round(engineering_hours_saved * hourly_cost, 2),
    }
