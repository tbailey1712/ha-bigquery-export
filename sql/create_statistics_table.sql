-- BigQuery Statistics Data Table
-- Purpose: Store Home Assistant long-term statistics (12+ years of aggregated data)
-- Created: 2025-11-28
-- Part of: Statistics Export Feature

CREATE TABLE IF NOT EXISTS `{project_id}.{dataset_id}.statistics_data` (
  -- Core Identity
  record_id STRING NOT NULL OPTIONS(description="Unique ID: {statistic_id}_{start_ts}"),
  statistic_id STRING NOT NULL OPTIONS(description="Entity ID or custom statistic ID"),
  entity_id STRING OPTIONS(description="Normalized entity_id (extracted from statistic_id)"),

  -- Timing
  start_ts TIMESTAMP NOT NULL OPTIONS(description="Start of statistical period (PARTITION KEY)"),
  created_ts TIMESTAMP OPTIONS(description="When this statistic was created in HA"),
  last_reset_ts TIMESTAMP OPTIONS(description="Last reset for cumulative sensors"),

  -- Statistical Values (one or more will be populated)
  mean FLOAT64 OPTIONS(description="Average value over the period"),
  min FLOAT64 OPTIONS(description="Minimum value in the period"),
  max FLOAT64 OPTIONS(description="Maximum value in the period"),
  sum FLOAT64 OPTIONS(description="Total/cumulative value (for energy, counters)"),
  state FLOAT64 OPTIONS(description="State value (for non-aggregated stats)"),

  -- Metadata
  source STRING OPTIONS(description="Source: 'recorder', 'external', etc."),
  unit_of_measurement STRING OPTIONS(description="Unit of measurement"),
  has_mean BOOL OPTIONS(description="Whether this stat includes mean values"),
  has_sum BOOL OPTIONS(description="Whether this stat includes sum values"),
  domain STRING OPTIONS(description="Entity domain (sensor, climate, etc.)"),
  friendly_name STRING OPTIONS(description="Human-readable name"),

  -- Flags
  is_hourly BOOL OPTIONS(description="True if this is an hourly aggregation"),
  is_daily BOOL OPTIONS(description="True if this is a daily aggregation"),
  period_seconds INT64 OPTIONS(description="Length of statistical period in seconds"),

  -- Export Metadata
  export_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP() OPTIONS(description="When exported to BigQuery"),
  export_batch_id STRING OPTIONS(description="Batch ID for tracking backfill progress")
)
PARTITION BY DATE(start_ts)
CLUSTER BY statistic_id, domain, entity_id
OPTIONS(
  description="Home Assistant long-term statistics - Hourly/daily aggregated sensor data from 2013+",
  labels=[("source", "home_assistant_statistics"), ("type", "aggregated_stats")],
  require_partition_filter=TRUE
);

-- Create a view for easy querying without partition filter requirement
CREATE OR REPLACE VIEW `{project_id}.{dataset_id}.statistics_data_view` AS
SELECT
  *,
  EXTRACT(YEAR FROM start_ts) as year,
  EXTRACT(MONTH FROM start_ts) as month,
  EXTRACT(DAY FROM start_ts) as day,
  EXTRACT(HOUR FROM start_ts) as hour
FROM `{project_id}.{dataset_id}.statistics_data`;

-- Verify table creation
SELECT
  table_name,
  table_type,
  ROUND(size_bytes / 1024 / 1024, 2) as size_mb,
  row_count
FROM `{project_id}.{dataset_id}.__TABLES__`
WHERE table_id = 'statistics_data';
