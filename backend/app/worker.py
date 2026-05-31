from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from typing import Any
from uuid import uuid4


def handler(event: dict[str, Any], _context: Any) -> dict[str, Any]:
    """Persist raw SQS integration events for replayable AWS ingestion.

    Glue performs the durable event normalization step. Keeping raw webhook
    payloads makes transformations replayable when schemas change.
    """

    import boto3

    region = os.getenv("AWS_REGION", "eu-central-1")
    bucket = os.environ["DELIVERYLENS_EVENTS_BUCKET"]
    table_name = os.environ["DELIVERYLENS_EVENTS_TABLE"]
    s3 = boto3.client("s3", region_name=region)
    table = boto3.resource("dynamodb", region_name=region).Table(table_name)
    processed = 0
    for record in event.get("Records", []):
        payload = json.loads(record["body"])
        event_id = str(uuid4())
        occurred_at = datetime.now(timezone.utc).isoformat()
        key = f"raw/year={occurred_at[:4]}/month={occurred_at[5:7]}/{event_id}.json"
        s3.put_object(
            Bucket=bucket,
            Key=key,
            Body=json.dumps(payload, separators=(",", ":")).encode("utf-8"),
            ContentType="application/json",
        )
        table.put_item(
            Item={
                "event_id": event_id,
                "occurred_at": occurred_at,
                "source": payload.get("source", "unknown"),
                "raw_s3_key": key,
                "status": "raw",
            }
        )
        processed += 1
    return {"processed": processed}
