"""BigQuery operations — table management and MERGE query builder.

This module centralizes the MERGE query template so it isn't duplicated
across batch insert and bulk export paths.
"""
from __future__ import annotations

import logging
import re

from .const import STATISTICS_SCHEMA, STATISTICS_TABLE_ID
from .utils import validate_bigquery_identifiers

_LOGGER = logging.getLogger(__name__)

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# All columns in the unified timeline schema that participate in MERGE.
# Order matters: these are used in the SELECT and INSERT clauses.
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


def partition_dates_for(rows) -> list[str]:
    """Return the sorted distinct YYYY-MM-DD dates of last_changed in staged rows.

    sensor_data is partitioned on DATE(last_changed). A row's last_changed is
    immutable, so any existing target row matching a staged row lives in one
    of these partitions. last_changed values are UTC ISO strings.
    """
    return sorted({r["last_changed"][:10] for r in rows if r.get("last_changed")})


def build_merge_query(
    target_project: str,
    target_dataset: str,
    target_table: str,
    source_project: str,
    source_dataset: str,
    source_table: str,
    partition_dates: list[str] | None = None,
) -> str:
    """Build an insert-only MERGE query from a temp table into the main table.

    A state row is identified by (entity_id, last_updated, record_type): HA
    writes one states row per last_updated, and attribute-only updates keep
    the old last_changed. Rows are immutable, so matched rows are skipped.

    Args:
        target_*: Fully-qualified parts for the destination table.
        source_*: Fully-qualified parts for the temp/staging table.
        partition_dates: Optional YYYY-MM-DD last_changed dates of the staged
            rows (see partition_dates_for), used for partition pruning.

    Returns:
        SQL MERGE statement string.
    """
    # Validate identifiers to prevent SQL injection
    validate_bigquery_identifiers(target_project, target_dataset, target_table)
    validate_bigquery_identifiers(source_project, source_dataset, source_table)

    target_fq = f"`{target_project}.{target_dataset}.{target_table}`"
    source_fq = f"`{source_project}.{source_dataset}.{source_table}`"

    col_list = ",\n                    ".join(MERGE_COLUMNS)

    # Partition filter for the ON clause. BigQuery only prunes on constants,
    # so the staged dates are inlined as literals.
    partition_filter = ""
    if partition_dates:
        for d in partition_dates:
            if not _DATE_RE.match(d):
                raise ValueError(f"Invalid partition date: {d!r}")
        date_list = ", ".join(f"'{d}'" for d in partition_dates)
        partition_filter = f"\n                   AND DATE(target.last_changed) IN ({date_list})"

    insert_cols = ",\n                    ".join(MERGE_COLUMNS)
    insert_vals = ",\n                    ".join(f"source.{c}" for c in MERGE_COLUMNS)

    return f"""
                MERGE {target_fq} AS target
                USING (
                  SELECT
                    {col_list}
                  FROM {source_fq}
                  QUALIFY ROW_NUMBER() OVER (
                    PARTITION BY entity_id, last_updated, record_type ORDER BY export_timestamp DESC
                  ) = 1
                ) AS source
                ON target.entity_id = source.entity_id
                   AND target.last_updated = source.last_updated
                   AND IFNULL(target.record_type, 'state') = IFNULL(source.record_type, 'state'){partition_filter}
                WHEN NOT MATCHED THEN
                  INSERT (
                    {insert_cols}
                  )
                  VALUES (
                    {insert_vals}
                  )
                """


# Columns of the statistics_data table, in schema order.
STATISTICS_COLUMNS = [
    "record_id", "statistic_id", "entity_id", "start_ts", "created_ts",
    "last_reset_ts", "mean", "min", "max", "sum", "state", "source",
    "unit_of_measurement", "has_mean", "has_sum", "domain", "friendly_name",
    "is_hourly", "is_daily", "period_seconds", "export_timestamp",
    "export_batch_id",
]


def statistics_table_definition(project: str, dataset: str):
    """Return the bigquery.Table definition for the long-term statistics table.

    Partitioned by day on start_ts with a required partition filter, so no
    query can scan the whole history by accident.
    """
    from google.cloud import bigquery

    validate_bigquery_identifiers(project, dataset, STATISTICS_TABLE_ID)
    table = bigquery.Table(
        f"{project}.{dataset}.{STATISTICS_TABLE_ID}",
        schema=[
            bigquery.SchemaField(field["name"], field["type"], field["mode"])
            for field in STATISTICS_SCHEMA
        ],
    )
    table.time_partitioning = bigquery.TimePartitioning(
        type_=bigquery.TimePartitioningType.DAY, field="start_ts"
    )
    table.require_partition_filter = True
    table.clustering_fields = ["statistic_id", "domain", "entity_id"]
    return table


def build_statistics_merge_query(
    target_project: str,
    target_dataset: str,
    target_table: str,
    source_project: str,
    source_dataset: str,
    source_table: str,
    partition_start: str,
    partition_end: str,
) -> str:
    """Build a MERGE of staged statistics rows into statistics_data.

    Rows are identified by record_id ({statistic_id}_{epoch of start_ts}),
    which also matches rows written before start_ts was stored as true UTC;
    a match rewrites the row, which repairs those rows' start_ts in place and
    picks up values HA recompiled. statistics_data requires a partition
    filter, so the ON clause carries a literal DATE(start_ts) range.

    Args:
        target_*: Fully-qualified parts for statistics_data.
        source_*: Fully-qualified parts for the staging table.
        partition_start: YYYY-MM-DD lower bound (inclusive).
        partition_end: YYYY-MM-DD upper bound (inclusive).
    """
    validate_bigquery_identifiers(target_project, target_dataset, target_table)
    validate_bigquery_identifiers(source_project, source_dataset, source_table)
    for d in (partition_start, partition_end):
        if not _DATE_RE.match(d):
            raise ValueError(f"Invalid partition date: {d!r}")

    target_fq = f"`{target_project}.{target_dataset}.{target_table}`"
    source_fq = f"`{source_project}.{source_dataset}.{source_table}`"
    col_list = ",\n                    ".join(STATISTICS_COLUMNS)
    update_set = ",\n                    ".join(
        f"{c} = source.{c}" for c in STATISTICS_COLUMNS if c != "record_id"
    )
    insert_vals = ",\n                    ".join(f"source.{c}" for c in STATISTICS_COLUMNS)

    return f"""
                MERGE {target_fq} AS target
                USING (
                  SELECT
                    {col_list}
                  FROM {source_fq}
                  QUALIFY ROW_NUMBER() OVER (PARTITION BY record_id ORDER BY export_timestamp DESC) = 1
                ) AS source
                ON target.record_id = source.record_id
                   AND DATE(target.start_ts) BETWEEN '{partition_start}' AND '{partition_end}'
                WHEN MATCHED THEN
                  UPDATE SET
                    {update_set}
                WHEN NOT MATCHED THEN
                  INSERT (
                    {col_list}
                  )
                  VALUES (
                    {insert_vals}
                  )
                """
