from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from threading import Lock
from typing import Any

from .config import settings


class JsonEventStore:
    """Small file-backed store used by the local runtime and tests.

    The AWS deployment writes immutable raw events to S3 and materialized event
    records to DynamoDB. The file-backed runtime keeps onboarding reproducible
    without treating SQLite or JSON as the production data lake.
    """

    def __init__(self, data_dir: Path | None = None) -> None:
        self.data_dir = data_dir or settings.data_dir
        self._lock = Lock()
        self._events: list[dict[str, Any]] = []
        self._recommendations: list[dict[str, Any]] = []
        self.reload()

    def reload(self) -> None:
        with self._lock:
            self._events = self._read_json("sample_events.json")
            self._recommendations = self._read_json("recommendations.json")

    def _read_json(self, filename: str) -> list[dict[str, Any]]:
        path = self.data_dir / filename
        if not path.exists():
            return []
        return json.loads(path.read_text(encoding="utf-8"))

    def events(self) -> list[dict[str, Any]]:
        with self._lock:
            return deepcopy(self._events)

    def recommendations(self) -> list[dict[str, Any]]:
        with self._lock:
            return deepcopy(self._recommendations)

    def add_event(self, event: dict[str, Any]) -> None:
        with self._lock:
            self._events.append(deepcopy(event))

    def review_recommendation(self, recommendation_id: str, decision: str) -> dict[str, Any]:
        with self._lock:
            for recommendation in self._recommendations:
                if recommendation["id"] == recommendation_id:
                    recommendation["status"] = decision
                    return deepcopy(recommendation)
        raise KeyError(recommendation_id)
