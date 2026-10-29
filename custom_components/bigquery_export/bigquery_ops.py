"""BigQuery operations — table management and MERGE query builder.

This module centralizes the MERGE query template so it isn't duplicated
across batch insert and bulk export paths.
"""
from __future__ import annotations

import logging

from .utils import validate_bigquery_identifiers

_LOGGER = logging.getLogger(__name__)

# All columns in the unified timeline schema that participate in MERGE.
# Order matters: these are used in SELECT, INSERT, and UPDATE clauses.
MERGE_COLUMNS = [
    "record_id", "timestamp", "record_type",
    "entity_id", "state", "attributes", "last_changed", "last_updated",
    "context_id", "context_user_id", "domain", "friendly_name",
    "unit_of_measurement", "area_id", "area_name", "labels",
    "event_type", "event_data", "triggered_by",
    "hour_of_day", "day_of_week", "is_weekend", "is_night", "time_of_day",
    "month", "season", "state_changed",
    "state_numeric", "temperature_value", "humidity_value",
    "power_value", "energy_value",
    "room", "device_category",
    "hvac_mode", "hvac_action", "target_temperature",
    "current_temperature", "fan_mode",
    "hour_sin", "hour_cos", "day_sin", "day_cos",
    "state_delta", "state_derivative", "time_since_last_change",
    "occupancy_score", "occupancy_confidence",
    "export_timestamp",
]

# Columns that get updated on MATCHED (excludes the ON-clause keys and export_timestamp)
_UPDATE_SKIP = {"entity_id", "last_changed", "export_timestamp"}
UPDATE_COLUMNS = [c for c in MERGE_COLUMNS if c not in _UPDATE_SKIP]


def build_merge_query(
    target_project: str,
    target_dataset: str,
    target_table: str,
    source_project: str,
    source_dataset: str,
    source_table: str,
    partition_start: str | None = None,
    partition_end: str | None = None,
) -> str:
    """Build a MERGE query from a temp table into the main table.

    Args:
        target_*: Fully-qualified parts for the destination table.
        source_*: Fully-qualified parts for the temp/staging table.
        partition_start: Optional YYYY-MM-DD for partition pruning (lower bound).
        partition_end: Optional YYYY-MM-DD for partition pruning (upper bound).

    Returns:
        SQL MERGE statement string.
    """
    # Validate identifiers to prevent SQL injection
    validate_bigquery_identifiers(target_project, target_dataset, target_table)
    validate_bigquery_identifiers(source_project, source_dataset, source_table)

    target_fq = f"`{target_project}.{target_dataset}.{target_table}`"
    source_fq = f"`{source_project}.{source_dataset}.{source_table}`"

    col_list = ",\n                    ".join(MERGE_COLUMNS)

    # Build partition filter for the ON clause
    partition_filter = ""
    if partition_start:
        partition_filter += f"\n                   AND DATE(target.last_changed) >= '{partition_start}'"
    if partition_end:
        partition_filter += f"\n                   AND DATE(target.last_changed) <= '{partition_end}'"

    update_set = ",\n                    ".join(
        f"{c} = source.{c}" for c in UPDATE_COLUMNS
    )

    insert_cols = ",\n                    ".join(MERGE_COLUMNS)
    insert_vals = ",\n                    ".join(f"source.{c}" for c in MERGE_COLUMNS)

    return f"""
                MERGE {target_fq} AS target
                USING (
                  SELECT
                    {col_list}
                  FROM {source_fq}
                  QUALIFY ROW_NUMBER() OVER (PARTITION BY entity_id, last_changed ORDER BY last_updated DESC) = 1
                ) AS source
                ON target.entity_id = source.entity_id
                   AND target.last_changed = source.last_changed{partition_filter}
                WHEN MATCHED THEN
                  UPDATE SET
                    {update_set}
                WHEN NOT MATCHED THEN
                  INSERT (
                    {insert_cols}
                  )
                  VALUES (
                    {insert_vals}
                  )
                """
