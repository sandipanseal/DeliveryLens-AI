from __future__ import annotations

import json
from typing import Any

from .config import settings


def enqueue_event(payload: dict[str, Any]) -> bool:
    """Queue an integration event when the AWS queue is configured."""

    import os

    queue_url = os.getenv("DELIVERYLENS_INGESTION_QUEUE_URL", "")
    if not queue_url:
        return False
    import boto3

    boto3.client("sqs", region_name=settings.aws_region).send_message(
        QueueUrl=queue_url,
        MessageBody=json.dumps(payload, separators=(",", ":")),
    )
    return True

