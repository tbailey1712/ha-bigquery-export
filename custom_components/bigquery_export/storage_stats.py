"""Storage statistics for the exported data.

Answers four questions from BigQuery metadata and one small query a day:
how much history is there, how fast is it growing, how many rows carry
attributes, and how the dataset sits against the BigQuery free tier and
what it costs each month.

No Home Assistant or Google imports: the BigQuery client is duck-typed so
the arithmetic can be tested on its own.
"""
from __future__ import annotations

import calendar
import logging
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta
from typing import Any

_LOGGER = logging.getLogger(__name__)

GIB = 1024**3
TIB = 1024**4

BILLING_LOGICAL = "LOGICAL"
BILLING_PHYSICAL = "PHYSICAL"


@dataclass(frozen=True)
class Pricing:
    """BigQuery on-demand list prices in USD (US multi-region)."""

    free_storage_gib: float = 10.0
    free_query_tib: float = 1.0
    logical_active_per_gib: float = 0.02
    logical_long_term_per_gib: float = 0.01
    physical_active_per_gib: float = 0.04
    physical_long_term_per_gib: float = 0.02
    query_per_tib: float = 6.25


# --- SQL ----------------------------------------------------------------------

def partitions_query(project: str, dataset: str, table: str) -> str:
    """Rows and bytes per day partition, read from table metadata."""
    return (
        "SELECT partition_id, total_rows, total_logical_bytes "
        f"FROM `{project}.{dataset}.INFORMATION_SCHEMA.PARTITIONS` "
        f"WHERE table_name = '{table}'"
    )


def richness_query(project: str, dataset: str, table: str, day: date) -> str:
    """Attribute coverage for one day partition of state rows."""
    return f"""
SELECT
  COUNT(*) AS total_rows,
  COUNTIF(LENGTH(TO_JSON_STRING(attributes)) > 4) AS with_attributes,
  COUNTIF(last_changed != last_updated) AS attribute_only,
  COUNT(DISTINCT entity_id) AS entities,
  AVG(LENGTH(TO_JSON_STRING(attributes))) AS avg_attribute_bytes,
  AVG(ARRAY_LENGTH(JSON_KEYS(
    IF(JSON_TYPE(attributes) = 'string',
       SAFE.PARSE_JSON(JSON_VALUE(attributes), wide_number_mode => 'round'),
       attributes), 1))) AS avg_attribute_keys
FROM `{project}.{dataset}.{table}`
WHERE DATE(last_changed) = '{day.isoformat()}' AND record_type = 'state'
"""


def query_usage_query(project: str, location: str) -> str:
    """Bytes billed to the project by queries so far this month."""
    return (
        "SELECT COUNT(*) AS jobs, IFNULL(SUM(total_bytes_billed), 0) AS bytes_billed "
        f"FROM `{project}.region-{location.lower()}`.INFORMATION_SCHEMA.JOBS_BY_PROJECT "
        "WHERE creation_time >= TIMESTAMP_TRUNC(CURRENT_TIMESTAMP(), MONTH) "
        "AND job_type = 'QUERY' AND statement_type != 'SCRIPT'"
    )


# --- arithmetic ---------------------------------------------------------------

def _get(row: Any, key: str, default: Any = None) -> Any:
    """Read a field from a dict or a BigQuery Row."""
    try:
        value = row[key]
    except (KeyError, TypeError, IndexError):
        return default
    return default if value is None else value


def _partition_day(partition_id: str) -> date | None:
    try:
        return datetime.strptime(partition_id, "%Y%m%d").date()
    except (TypeError, ValueError):
        return None


def summarize_partitions(rows: list[Any], today: date) -> dict[str, Any]:
    """History span and week-over-week growth from day partitions.

    Growth compares the last seven complete days with the seven before;
    today is left out because it is still filling.
    """
    total_rows = 0
    by_day: dict[date, tuple[int, int]] = {}
    for row in rows:
        count = int(_get(row, "total_rows", 0))
        size = int(_get(row, "total_logical_bytes", 0))
        total_rows += count
        day = _partition_day(_get(row, "partition_id"))
        if day is not None and count > 0:
            by_day[day] = (count, size)

    def window(first_days_ago: int, last_days_ago: int) -> tuple[int, int, int]:
        days = [
            by_day[today - timedelta(days=n)]
            for n in range(last_days_ago, first_days_ago + 1)
            if today - timedelta(days=n) in by_day
        ]
        return sum(d[0] for d in days), sum(d[1] for d in days), len(days)

    rows_last, bytes_last, _ = window(7, 1)
    rows_prev, _, days_prev = window(14, 8)

    stats: dict[str, Any] = {
        "total_rows": total_rows,
        "oldest_date": None,
        "newest_date": None,
        "weeks_of_data": None,
        "days_with_data": len(by_day),
        "missing_days": None,
        "rows_last_7_days": rows_last,
        "rows_previous_7_days": rows_prev,
        "rows_per_day": round(rows_last / 7),
        "row_growth_pct": (
            round((rows_last - rows_prev) / rows_prev * 100, 1)
            if days_prev and rows_prev
            else None
        ),
        "bytes_last_7_days": bytes_last,
        "bytes_per_day": round(bytes_last / 7),
        "projected_bytes_30_days": round(bytes_last / 7 * 30),
    }
    if by_day:
        oldest, newest = min(by_day), max(by_day)
        span = (newest - oldest).days + 1
        stats.update(
            oldest_date=oldest.isoformat(),
            newest_date=newest.isoformat(),
            weeks_of_data=round(span / 7, 1),
            missing_days=span - len(by_day),
        )
    return stats


def monthly_storage_cost(
    active_bytes: int,
    long_term_bytes: int,
    active_price: float,
    long_term_price: float,
    free_gib: float,
) -> float:
    """Monthly storage cost in USD; the free tier comes off active storage first."""
    active = active_bytes / GIB
    long_term = long_term_bytes / GIB
    billable_active = max(0.0, active - free_gib)
    free_left = max(0.0, free_gib - active)
    billable_long_term = max(0.0, long_term - free_left)
    return round(billable_active * active_price + billable_long_term * long_term_price, 2)


def summarize_storage(
    tables: list[dict[str, Any]], billing_model: str | None, pricing: Pricing
) -> dict[str, Any]:
    """Dataset size, free-tier use and monthly cost under both billing models."""
    model = (billing_model or BILLING_LOGICAL).upper()
    if model not in (BILLING_LOGICAL, BILLING_PHYSICAL):
        model = BILLING_LOGICAL

    def total(key: str) -> int:
        return sum(int(t.get(key) or 0) for t in tables)

    active_logical = total("active_logical_bytes")
    long_logical = total("long_term_logical_bytes")
    active_physical = total("active_physical_bytes")
    long_physical = total("long_term_physical_bytes")
    logical = active_logical + long_logical
    physical = active_physical + long_physical

    cost_logical = monthly_storage_cost(
        active_logical,
        long_logical,
        pricing.logical_active_per_gib,
        pricing.logical_long_term_per_gib,
        pricing.free_storage_gib,
    )
    cost_physical = monthly_storage_cost(
        active_physical,
        long_physical,
        pricing.physical_active_per_gib,
        pricing.physical_long_term_per_gib,
        pricing.free_storage_gib,
    )
    physical_billed = model == BILLING_PHYSICAL
    cost = cost_physical if physical_billed else cost_logical
    billed_bytes = physical if physical_billed else logical
    cheaper = BILLING_PHYSICAL if cost_physical <= cost_logical else BILLING_LOGICAL
    if cost_physical == cost_logical:
        cheaper = model

    return {
        "billing_model": model,
        "logical_bytes": logical,
        "physical_bytes": physical,
        "active_logical_bytes": active_logical,
        "long_term_logical_bytes": long_logical,
        "active_physical_bytes": active_physical,
        "long_term_physical_bytes": long_physical,
        "compression_ratio": round(logical / physical, 1) if physical else None,
        "free_storage_used_pct": round(
            billed_bytes / (pricing.free_storage_gib * GIB) * 100, 1
        ),
        "storage_cost": cost,
        "storage_cost_logical": cost_logical,
        "storage_cost_physical": cost_physical,
        "cheaper_billing_model": cheaper,
        "billing_model_saving": round(cost - min(cost_logical, cost_physical), 2),
        "tables": sorted(
            (
                {
                    "name": t["name"],
                    "rows": int(t.get("rows") or 0),
                    "logical_bytes": int(t.get("active_logical_bytes") or 0)
                    + int(t.get("long_term_logical_bytes") or 0),
                    "physical_bytes": int(t.get("active_physical_bytes") or 0)
                    + int(t.get("long_term_physical_bytes") or 0),
                }
                for t in tables
            ),
            key=lambda t: t["logical_bytes"],
            reverse=True,
        ),
    }


def summarize_richness(row: Any | None) -> dict[str, Any]:
    """Share of one day's state rows that carry attributes."""
    stats: dict[str, Any] = {
        "richness_day": None,
        "richness_rows": None,
        "attribute_rows_pct": None,
        "attribute_only_rows_pct": None,
        "entities": None,
        "avg_attribute_bytes": None,
        "avg_attribute_keys": None,
    }
    if row is None:
        return stats
    day = _get(row, "day")
    total = int(_get(row, "total_rows", 0))
    stats["richness_day"] = day.isoformat() if day else None
    stats["richness_rows"] = total
    if not total:
        return stats
    avg_bytes = _get(row, "avg_attribute_bytes")
    avg_keys = _get(row, "avg_attribute_keys")
    stats.update(
        attribute_rows_pct=round(int(_get(row, "with_attributes", 0)) / total * 100, 1),
        attribute_only_rows_pct=round(
            int(_get(row, "attribute_only", 0)) / total * 100, 1
        ),
        entities=int(_get(row, "entities", 0)),
        avg_attribute_bytes=round(avg_bytes) if avg_bytes is not None else None,
        avg_attribute_keys=round(avg_keys, 1) if avg_keys is not None else None,
    )
    return stats


def summarize_queries(row: Any | None, today: date, pricing: Pricing) -> dict[str, Any]:
    """Month-to-date query bytes against the free tier, projected to month end."""
    stats: dict[str, Any] = {
        "query_bytes_billed": None,
        "query_jobs": None,
        "free_query_used_pct": None,
        "free_query_projected_pct": None,
        "query_cost": None,
        "query_cost_projected": None,
    }
    if row is None:
        return stats
    billed = int(_get(row, "bytes_billed", 0))
    free_bytes = pricing.free_query_tib * TIB
    days_in_month = calendar.monthrange(today.year, today.month)[1]
    projected = billed * days_in_month / today.day

    def cost(used: float) -> float:
        return round(max(0.0, used - free_bytes) / TIB * pricing.query_per_tib, 2)

    stats.update(
        query_bytes_billed=billed,
        query_jobs=int(_get(row, "jobs", 0)),
        free_query_used_pct=round(billed / free_bytes * 100, 1),
        free_query_projected_pct=round(projected / free_bytes * 100, 1),
        query_cost=cost(billed),
        query_cost_projected=cost(projected),
    )
    return stats


def build_stats(
    *,
    tables: list[dict[str, Any]],
    billing_model: str | None,
    partitions: list[Any],
    richness: Any | None,
    query_usage: Any | None,
    today: date,
    errors: dict[str, str],
    pricing: Pricing | None = None,
) -> dict[str, Any]:
    """Combine every source into the flat dict the sensors read."""
    pricing = pricing or Pricing()
    stats: dict[str, Any] = {}
    stats.update(summarize_partitions(partitions, today))
    stats.update(summarize_storage(tables, billing_model, pricing))
    stats.update(summarize_richness(richness))
    stats.update(summarize_queries(query_usage, today, pricing))
    stats["monthly_cost"] = round(
        stats["storage_cost"] + (stats["query_cost_projected"] or 0.0), 2
    )
    stats["pricing"] = asdict(pricing)
    stats["errors"] = dict(errors)
    return stats


# --- collection ---------------------------------------------------------------

def _table_sizes(client: Any, dataset_ref: str) -> list[dict[str, Any]]:
    """Size of every stored table in the dataset, from table metadata."""
    tables = []
    for item in client.list_tables(dataset_ref):
        props = client.get_table(item)._properties
        if props.get("type", "TABLE") not in ("TABLE", "MATERIALIZED_VIEW", "SNAPSHOT"):
            continue
        tables.append(
            {
                "name": item.table_id,
                "rows": int(props.get("numRows") or 0),
                "active_logical_bytes": int(props.get("numActiveLogicalBytes") or 0),
                "long_term_logical_bytes": int(props.get("numLongTermLogicalBytes") or 0),
                "active_physical_bytes": int(props.get("numActivePhysicalBytes") or 0),
                "long_term_physical_bytes": int(props.get("numLongTermPhysicalBytes") or 0),
            }
        )
    return tables


def collect_storage_stats(
    client: Any, project: str, dataset: str, table: str, now: datetime
) -> dict[str, Any]:
    """Gather all storage statistics. Blocking: run in an executor.

    Each source is collected on its own, so a missing permission (query
    history needs bigquery.jobs.listAll) leaves the rest intact.
    """
    today = now.date()
    dataset_ref = f"{project}.{dataset}"
    errors: dict[str, str] = {}

    def attempt(name: str, fetch: Any, default: Any) -> Any:
        try:
            return fetch()
        except Exception as err:  # noqa: BLE001 - one failed source must not stop the rest
            _LOGGER.warning("Storage statistics: %s unavailable: %s", name, err)
            errors[name] = str(err)[:300]
            return default

    def first_row(sql: str) -> Any | None:
        rows = list(client.query(sql).result())
        return rows[0] if rows else None

    ds = attempt("dataset", lambda: client.get_dataset(dataset_ref), None)
    billing_model = getattr(ds, "_properties", {}).get("storageBillingModel") if ds else None
    location = getattr(ds, "location", None) or "US"

    tables = attempt("tables", lambda: _table_sizes(client, dataset_ref), [])
    partitions = attempt(
        "partitions",
        lambda: list(client.query(partitions_query(project, dataset, table)).result()),
        [],
    )

    richness_day = today - timedelta(days=1)
    richness = attempt(
        "richness",
        lambda: first_row(richness_query(project, dataset, table, richness_day)),
        None,
    )
    if richness is not None:
        richness = {**{k: _get(richness, k) for k in (
            "total_rows", "with_attributes", "attribute_only", "entities",
            "avg_attribute_bytes", "avg_attribute_keys",
        )}, "day": richness_day}

    query_usage = attempt(
        "query_usage", lambda: first_row(query_usage_query(project, location)), None
    )

    stats = build_stats(
        tables=tables,
        billing_model=billing_model,
        partitions=partitions,
        richness=richness,
        query_usage=query_usage,
        today=today,
        errors=errors,
    )
    stats["updated"] = now.isoformat()
    return stats
