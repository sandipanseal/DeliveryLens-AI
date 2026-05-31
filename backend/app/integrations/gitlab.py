from __future__ import annotations

import json
from typing import Any
from urllib.request import Request, urlopen

from ..config import settings


PROJECT_FLOW_QUERY = """
query ProjectFlow($fullPath: ID!) {
  project(fullPath: $fullPath) {
    id
    name
    mergeRequests(first: 20, sort: UPDATED_DESC) {
      nodes {
        iid
        title
        state
        createdAt
        mergedAt
        webUrl
        headPipeline { id status duration }
      }
    }
  }
}
""".strip()


class GitLabGraphQLClient:
    def __init__(self, base_url: str | None = None, token: str | None = None) -> None:
        self.base_url = (base_url or settings.gitlab_base_url).rstrip("/")
        self.token = token if token is not None else settings.gitlab_token

    @property
    def configured(self) -> bool:
        return bool(self.token and settings.gitlab_project_full_path)

    def execute(self, query: str, variables: dict[str, Any]) -> dict[str, Any]:
        if not self.token:
            raise RuntimeError("GITLAB_TOKEN is required for live GraphQL requests")
        body = json.dumps({"query": query, "variables": variables}).encode("utf-8")
        request = Request(
            f"{self.base_url}/api/graphql",
            data=body,
            method="POST",
            headers={
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
                "User-Agent": "DeliveryLens-AI/1.0",
            },
        )
        with urlopen(request, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
        if payload.get("errors"):
            raise RuntimeError(f"GitLab GraphQL returned errors: {payload['errors']}")
        return payload["data"]

    def fetch_project_flow(self, full_path: str | None = None) -> dict[str, Any]:
        project_path = full_path or settings.gitlab_project_full_path
        if not project_path:
            raise RuntimeError("GITLAB_PROJECT_FULL_PATH is required")
        return self.execute(PROJECT_FLOW_QUERY, {"fullPath": project_path})

