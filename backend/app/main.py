from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .aws_runtime import enqueue_event
from .config import settings
from .diagnosis import diagnose
from .integrations.gitlab import GitLabGraphQLClient
from .integrations.jira import JiraRestClient
from .metrics import metric_summary, roi_summary, ticket_rows
from .security import verify_gitlab_token, verify_hmac_signature
from .store import JsonEventStore
from .text2sql import UnsupportedQuestion, answer_question

app = FastAPI(
    title="DeliveryLens AI",
    version="0.1.0",
    description="Enterprise software-delivery workflow diagnosis with measurable ROI.",
)
store = JsonEventStore()


class QueryRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class ReviewRequest(BaseModel):
    decision: str = Field(pattern="^(approved|rejected)$")


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "bootstrap_data": settings.bootstrap_data,
        "version": app.version,
    }


@app.get("/api/dashboard")
def dashboard() -> dict[str, Any]:
    events = store.events()
    return {
        "metrics": metric_summary(events),
        "roi": roi_summary(events, settings.hourly_engineering_cost),
        "diagnoses": diagnose(events),
        "recommendations": store.recommendations(),
        "ai_services": {
            "runtime": {
                "name": "Auditable diagnosis baseline",
                "mode": "deterministic",
                "configured": True,
            },
            "dspy_optimizer": {
                "name": "DSPy prompt optimizer",
                "mode": "offline",
                "configured": bool(settings.openai_api_key),
                "model": settings.dspy_model,
            },
        },
        "integrations": {
            "jira": {"configured": JiraRestClient().configured, "transport": "REST API v3"},
            "gitlab": {
                "configured": GitLabGraphQLClient().configured,
                "transport": "GraphQL + webhooks",
            },
        },
    }


@app.get("/api/tickets")
def tickets() -> list[dict[str, Any]]:
    return ticket_rows(store.events())


@app.post("/api/query")
def query(payload: QueryRequest) -> dict[str, Any]:
    try:
        return answer_question(payload.question, store.events())
    except UnsupportedQuestion as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/recommendations/{recommendation_id}/review")
def review_recommendation(recommendation_id: str, payload: ReviewRequest) -> dict[str, Any]:
    try:
        return store.review_recommendation(recommendation_id, payload.decision)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Recommendation not found") from exc


@app.get("/api/integrations/gitlab/sample-query")
def gitlab_sample_query() -> dict[str, str]:
    from .integrations.gitlab import PROJECT_FLOW_QUERY

    return {"endpoint": "/api/graphql", "query": PROJECT_FLOW_QUERY}


@app.post("/api/integrations/gitlab/sync")
def gitlab_sync() -> dict[str, Any]:
    client = GitLabGraphQLClient()
    if not client.configured:
        return {
            "mode": "configuration_required",
            "message": "Set GITLAB_TOKEN and GITLAB_PROJECT_FULL_PATH to enable sync.",
        }
    return {"mode": "live", "data": client.fetch_project_flow()}


@app.post("/api/integrations/jira/sync")
def jira_sync() -> dict[str, Any]:
    client = JiraRestClient()
    if not client.configured:
        return {
            "mode": "configuration_required",
            "message": "Set Jira credentials to enable sync.",
        }
    return {"mode": "live", "data": client.search_recent_issues()}


@app.post("/api/webhooks/jira")
async def jira_webhook(
    request: Request, x_deliverylens_signature: str = Header(default="")
) -> dict[str, str]:
    body = await request.body()
    if not verify_hmac_signature(body, x_deliverylens_signature, settings.jira_webhook_secret):
        raise HTTPException(status_code=401, detail="Invalid Jira webhook signature")
    enqueue_event({"source": "jira", "payload": body.decode("utf-8")})
    return {"status": "accepted"}


@app.post("/api/webhooks/gitlab")
async def gitlab_webhook(
    request: Request, x_gitlab_token: str = Header(default="")
) -> dict[str, str]:
    body = await request.body()
    if not verify_gitlab_token(x_gitlab_token, settings.gitlab_webhook_secret):
        raise HTTPException(status_code=401, detail="Invalid GitLab webhook token")
    enqueue_event({"source": "gitlab", "payload": body.decode("utf-8")})
    return {"status": "accepted"}


frontend_dir = Path(__file__).resolve().parents[2] / "frontend"
if frontend_dir.exists():
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
