from __future__ import annotations

import base64
import json
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from ..config import settings


class JiraRestClient:
    def __init__(
        self,
        base_url: str | None = None,
        email: str | None = None,
        api_token: str | None = None,
    ) -> None:
        self.base_url = (base_url or settings.jira_base_url).rstrip("/")
        self.email = email if email is not None else settings.jira_email
        self.api_token = api_token if api_token is not None else settings.jira_api_token

    @property
    def configured(self) -> bool:
        return bool(self.base_url and self.email and self.api_token)

    def _request(self, path: str, params: dict[str, str] | None = None) -> dict[str, Any]:
        if not self.configured:
            raise RuntimeError("JIRA_BASE_URL, JIRA_EMAIL and JIRA_API_TOKEN are required")
        query = f"?{urlencode(params)}" if params else ""
        credentials = base64.b64encode(f"{self.email}:{self.api_token}".encode()).decode()
        request = Request(
            f"{self.base_url}{path}{query}",
            headers={
                "Authorization": f"Basic {credentials}",
                "Accept": "application/json",
                "User-Agent": "DeliveryLens-AI/1.0",
            },
        )
        with urlopen(request, timeout=15) as response:
            return json.loads(response.read().decode("utf-8"))

    def search_recent_issues(self, jql: str = "updated >= -14d ORDER BY updated DESC") -> dict[str, Any]:
        return self._request(
            "/rest/api/3/search/jql",
            {"jql": jql, "maxResults": "50", "fields": "summary,status,created,updated,labels"},
        )

