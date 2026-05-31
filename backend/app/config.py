from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")


def _bool_env(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    bootstrap_data: bool = _bool_env("DELIVERYLENS_BOOTSTRAP_DATA", True)
    data_dir: Path = Path(os.getenv("DELIVERYLENS_DATA_DIR", "data"))
    hourly_engineering_cost: float = float(
        os.getenv("DELIVERYLENS_HOURLY_ENGINEERING_COST", "75")
    )
    api_token: str = os.getenv("DELIVERYLENS_API_TOKEN", "change-me-for-shared-environments")
    jira_base_url: str = os.getenv("JIRA_BASE_URL", "")
    jira_email: str = os.getenv("JIRA_EMAIL", "")
    jira_api_token: str = os.getenv("JIRA_API_TOKEN", "")
    jira_webhook_secret: str = os.getenv("JIRA_WEBHOOK_SECRET", "")
    gitlab_base_url: str = os.getenv("GITLAB_BASE_URL", "https://gitlab.com")
    gitlab_token: str = os.getenv("GITLAB_TOKEN", "")
    gitlab_project_full_path: str = os.getenv("GITLAB_PROJECT_FULL_PATH", "")
    gitlab_webhook_secret: str = os.getenv("GITLAB_WEBHOOK_SECRET", "")
    aws_region: str = os.getenv("AWS_REGION", "eu-central-1")
    events_bucket: str = os.getenv("DELIVERYLENS_EVENTS_BUCKET", "")
    events_table: str = os.getenv("DELIVERYLENS_EVENTS_TABLE", "")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    dspy_model: str = os.getenv("DSPY_MODEL", "openai/gpt-4.1-mini")


settings = Settings()
