"""AWS Glue PySpark job: raw delivery events -> curated ticket flow metrics.

Arguments:
  --JOB_NAME
  --SOURCE_PATH  s3://bucket/normalized/
  --TARGET_PATH  s3://bucket/gold/ticket-flow-metrics/
"""

import sys

from awsglue.utils import getResolvedOptions
from pyspark.sql import SparkSession
from pyspark.sql import functions as F


args = getResolvedOptions(sys.argv, ["JOB_NAME", "SOURCE_PATH", "TARGET_PATH"])
spark = SparkSession.builder.appName(args["JOB_NAME"]).getOrCreate()

events = (
    spark.read.json(args["SOURCE_PATH"])
    .withColumn("event_ts", F.to_timestamp("occurred_at"))
    .withColumn("duration_minutes", F.coalesce(F.col("duration_minutes"), F.lit(0.0)))
)

metrics = (
    events.groupBy("ticket_key", "team", "sprint")
    .agg(
        F.max(F.when(F.col("event_type") == "ticket_created", F.col("event_ts"))).alias(
            "created_at"
        ),
        F.max(F.when(F.col("event_type") == "deployed", F.col("event_ts"))).alias("deployed_at"),
        F.max(
            F.when(F.col("event_type") == "merge_request_opened", F.col("event_ts"))
        ).alias("mr_opened_at"),
        F.max(F.when(F.col("event_type") == "review_started", F.col("event_ts"))).alias(
            "review_started_at"
        ),
        F.max(F.when(F.col("event_type") == "blocked", F.col("event_ts"))).alias("blocked_at"),
        F.max(F.when(F.col("event_type") == "unblocked", F.col("event_ts"))).alias(
            "unblocked_at"
        ),
        F.sum(F.when(F.col("event_type") == "pipeline_failed", 1).otherwise(0)).alias(
            "pipeline_failures"
        ),
        F.sum(
            F.when(F.col("event_type") == "pipeline_failed", F.col("duration_minutes")).otherwise(
                0.0
            )
        ).alias("wasted_ci_minutes"),
    )
    .withColumn(
        "cycle_time_hours",
        (F.unix_timestamp("deployed_at") - F.unix_timestamp("created_at")) / 3600,
    )
    .withColumn(
        "review_pickup_hours",
        (F.unix_timestamp("review_started_at") - F.unix_timestamp("mr_opened_at")) / 3600,
    )
    .withColumn(
        "blocked_hours",
        F.when(
            F.col("blocked_at").isNotNull() & F.col("unblocked_at").isNotNull(),
            (F.unix_timestamp("unblocked_at") - F.unix_timestamp("blocked_at")) / 3600,
        ).otherwise(0.0),
    )
)

metrics.write.mode("overwrite").partitionBy("sprint", "team").parquet(args["TARGET_PATH"])

