# Databricks notebook source
# MAGIC %md
# MAGIC # DeliveryLens AI: workflow metrics and ROI analysis
# MAGIC This notebook reproduces the curated metric layer from normalized Jira and
# MAGIC GitLab events. Upload `data/sample_events.json` to a Databricks volume or
# MAGIC workspace file, then update `SOURCE_PATH`.

# COMMAND ----------

from pyspark.sql import functions as F

SOURCE_PATH = "/Volumes/deliverylens/bootstrap/events/sample_events.json"

events = (
    spark.read.option("multiline", "true")
    .json(SOURCE_PATH)
    .withColumn("event_ts", F.to_timestamp("occurred_at"))
    .withColumn("duration_minutes", F.coalesce(F.col("duration_minutes"), F.lit(0.0)))
)

# COMMAND ----------

metrics = (
    events.groupBy("ticket_key", "team", "sprint")
    .agg(
        F.max(F.when(F.col("event_type") == "ticket_created", F.col("event_ts"))).alias("created_at"),
        F.max(F.when(F.col("event_type") == "deployed", F.col("event_ts"))).alias("deployed_at"),
        F.max(F.when(F.col("event_type") == "merge_request_opened", F.col("event_ts"))).alias("mr_opened_at"),
        F.max(F.when(F.col("event_type") == "review_started", F.col("event_ts"))).alias("review_started_at"),
        F.max(F.when(F.col("event_type") == "blocked", F.col("event_ts"))).alias("blocked_at"),
        F.max(F.when(F.col("event_type") == "unblocked", F.col("event_ts"))).alias("unblocked_at"),
        F.sum(F.when(F.col("event_type") == "pipeline_failed", 1).otherwise(0)).alias("pipeline_failures"),
        F.sum(F.when(F.col("event_type") == "pipeline_failed", F.col("duration_minutes")).otherwise(0.0)).alias("wasted_ci_minutes"),
    )
    .withColumn("cycle_time_hours", (F.unix_timestamp("deployed_at") - F.unix_timestamp("created_at")) / 3600)
    .withColumn("review_pickup_hours", (F.unix_timestamp("review_started_at") - F.unix_timestamp("mr_opened_at")) / 3600)
    .withColumn(
        "blocked_hours",
        F.when(
            F.col("blocked_at").isNotNull() & F.col("unblocked_at").isNotNull(),
            (F.unix_timestamp("unblocked_at") - F.unix_timestamp("blocked_at")) / 3600,
        ).otherwise(0.0),
    )
)

display(metrics.orderBy(F.desc("cycle_time_hours")))

# COMMAND ----------

roi = (
    metrics.groupBy("sprint")
    .agg(
        F.expr("percentile_approx(cycle_time_hours, 0.5)").alias("median_cycle_time_hours"),
        F.sum("review_pickup_hours").alias("review_wait_hours"),
        F.sum("blocked_hours").alias("blocked_hours"),
        F.sum("wasted_ci_minutes").alias("wasted_ci_minutes"),
    )
    .orderBy("sprint")
)

display(roi)
