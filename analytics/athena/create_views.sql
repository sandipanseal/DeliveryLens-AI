-- Run after the Glue job writes Parquet files and a crawler or table definition
-- exposes deliverylens_gold.ticket_flow_metrics_raw.
CREATE OR REPLACE VIEW deliverylens_gold.ticket_flow_metrics AS
SELECT
  ticket_key,
  team,
  sprint,
  created_at,
  deployed_at,
  cycle_time_hours,
  review_pickup_hours,
  blocked_hours,
  pipeline_failures,
  wasted_ci_minutes
FROM deliverylens_gold.ticket_flow_metrics_raw;

-- Text2SQL must query this curated view through the deliverylens-ai-readonly
-- Athena workgroup. Do not grant mutation permissions to the application role.

