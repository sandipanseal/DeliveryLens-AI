from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from .metrics import ticket_rows


class UnsupportedQuestion(ValueError):
    pass


@dataclass(frozen=True)
class QueryResult:
    question: str
    intent: str
    sql: str
    columns: list[str]
    rows: list[dict[str, Any]]
    guardrails: list[str]


def answer_question(question: str, events: list[dict[str, Any]]) -> dict[str, Any]:
    """Compile natural language into an allowlisted analytics query.

    The local runtime executes equivalent Python aggregation. The returned SQL is
    the read-only Athena query a production adapter may execute after the same
    allowlist check. Arbitrary generated SQL is never executed.
    """

    lowered = question.lower().strip()
    rows = ticket_rows(events)
    guardrails = [
        "read-only curated view: deliverylens_gold.ticket_flow_metrics",
        "allowlisted query templates only",
        "no arbitrary SQL execution",
        "Athena workgroup byte-scan limit required in AWS",
    ]

    if "review" in lowered and any(word in lowered for word in {"slow", "most", "long", "wait"}):
        ranked = sorted(rows, key=lambda row: row.get("review_pickup_hours", 0), reverse=True)[:5]
        result = QueryResult(
            question=question,
            intent="slowest_review_pickup",
            sql=(
                "SELECT ticket_key, team, review_pickup_hours "
                "FROM deliverylens_gold.ticket_flow_metrics "
                "ORDER BY review_pickup_hours DESC LIMIT 5"
            ),
            columns=["ticket_key", "team", "review_pickup_hours"],
            rows=[
                {
                    "ticket_key": row["ticket_key"],
                    "team": row["team"],
                    "review_pickup_hours": row.get("review_pickup_hours", 0),
                }
                for row in ranked
            ],
            guardrails=guardrails,
        )
        return asdict(result)

    if "blocked" in lowered:
        ranked = sorted(rows, key=lambda row: row.get("blocked_hours", 0), reverse=True)[:5]
        result = QueryResult(
            question=question,
            intent="most_blocked_work",
            sql=(
                "SELECT ticket_key, team, blocked_hours "
                "FROM deliverylens_gold.ticket_flow_metrics "
                "ORDER BY blocked_hours DESC LIMIT 5"
            ),
            columns=["ticket_key", "team", "blocked_hours"],
            rows=[
                {
                    "ticket_key": row["ticket_key"],
                    "team": row["team"],
                    "blocked_hours": row.get("blocked_hours", 0),
                }
                for row in ranked
            ],
            guardrails=guardrails,
        )
        return asdict(result)

    if any(word in lowered for word in {"pipeline", "ci", "failure"}):
        ranked = sorted(rows, key=lambda row: row.get("wasted_ci_minutes", 0), reverse=True)[:5]
        result = QueryResult(
            question=question,
            intent="ci_retry_waste",
            sql=(
                "SELECT ticket_key, team, pipeline_failures, wasted_ci_minutes "
                "FROM deliverylens_gold.ticket_flow_metrics "
                "ORDER BY wasted_ci_minutes DESC LIMIT 5"
            ),
            columns=["ticket_key", "team", "pipeline_failures", "wasted_ci_minutes"],
            rows=[
                {
                    "ticket_key": row["ticket_key"],
                    "team": row["team"],
                    "pipeline_failures": row.get("pipeline_failures", 0),
                    "wasted_ci_minutes": row.get("wasted_ci_minutes", 0),
                }
                for row in ranked
            ],
            guardrails=guardrails,
        )
        return asdict(result)

    if any(word in lowered for word in {"cycle", "delivery", "deploy"}):
        ranked = sorted(rows, key=lambda row: row.get("cycle_time_hours", 0), reverse=True)[:5]
        result = QueryResult(
            question=question,
            intent="slowest_cycle_time",
            sql=(
                "SELECT ticket_key, team, cycle_time_hours "
                "FROM deliverylens_gold.ticket_flow_metrics "
                "ORDER BY cycle_time_hours DESC LIMIT 5"
            ),
            columns=["ticket_key", "team", "cycle_time_hours"],
            rows=[
                {
                    "ticket_key": row["ticket_key"],
                    "team": row["team"],
                    "cycle_time_hours": row.get("cycle_time_hours", 0),
                }
                for row in ranked
            ],
            guardrails=guardrails,
        )
        return asdict(result)

    raise UnsupportedQuestion(
        "Supported questions cover review delays, blocked work, CI failures and cycle time."
    )
