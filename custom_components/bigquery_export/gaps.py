"""Find days the recorder holds that BigQuery does not.

A gap is a run of UTC days with state rows in the local recorder database
and no rows in the BigQuery table. Days are compared, not rows: filters
legitimately drop rows, but a day with no exported rows at all means
exports did not run or failed.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import Any, Iterable

from sqlalchemy import text

_DAY_SECONDS = 86400

_RANGE_QUERY = text(
    "SELECT MIN(last_updated_ts) AS oldest, MAX(last_updated_ts) AS newest "
    "FROM states WHERE last_updated_ts IS NOT NULL"
)
_DAY_COUNT_QUERY = text(
    "SELECT COUNT(*) FROM states "
    "WHERE last_updated_ts >= :start_ts AND last_updated_ts < :end_ts"
)


_RANGE_SUMMARY_QUERY = text(
    "SELECT COUNT(*) AS total, COUNT(DISTINCT metadata_id) AS entities FROM states "
    "WHERE last_updated_ts >= :start_ts AND last_updated_ts < :end_ts"
)


def _day_start_ts(day: date) -> float:
    return datetime(day.year, day.month, day.day, tzinfo=timezone.utc).timestamp()


def _count_days(session, first: date, last: date) -> dict[date, int]:
    counts: dict[date, int] = {}
    day = first
    while day <= last:
        start_ts = _day_start_ts(day)
        counts[day] = session.execute(
            _DAY_COUNT_QUERY, {"start_ts": start_ts, "end_ts": start_ts + _DAY_SECONDS}
        ).scalar() or 0
        day += timedelta(days=1)
    return counts


def range_summary(session, first: date, last: date) -> dict[str, int]:
    """Rows, distinct entities and days with data for UTC days first..last inclusive."""
    row = session.execute(
        _RANGE_SUMMARY_QUERY,
        {"start_ts": _day_start_ts(first), "end_ts": _day_start_ts(last) + _DAY_SECONDS},
    ).fetchone()
    counts = _count_days(session, first, last)
    return {
        "total_records": row[0] or 0,
        "unique_entities": row[1] or 0,
        "days_of_data": sum(1 for count in counts.values() if count),
    }


def _utc_day(ts: float) -> date:
    return datetime.fromtimestamp(ts, tz=timezone.utc).date()


def daily_state_counts(session) -> dict[date, int]:
    """Count recorder state rows per UTC day, for every day the recorder spans.

    One indexed range count per day keeps this portable across SQLite,
    MariaDB/MySQL and PostgreSQL. Blocking; call from an executor.
    """
    row = session.execute(_RANGE_QUERY).fetchone()
    if not row or row[0] is None or row[1] is None:
        return {}

    return _count_days(session, _utc_day(row[0]), _utc_day(row[1]))


def exported_days_from_partitions(partitions: Iterable[Any]) -> set[date]:
    """Days that hold rows in BigQuery, from INFORMATION_SCHEMA.PARTITIONS rows."""
    days: set[date] = set()
    for partition in partitions:
        partition_id = partition["partition_id"]
        if not partition["total_rows"] or not partition_id or not partition_id.isdigit():
            continue
        if len(partition_id) != 8:
            continue
        days.add(date(int(partition_id[:4]), int(partition_id[4:6]), int(partition_id[6:8])))
    return days


def find_gap_days(
    local_counts: dict[date, int],
    exported_days: set[date],
    *,
    today: date,
    min_gap_hours: int = 4,
) -> list[dict[str, Any]]:
    """Group local days missing from BigQuery into gaps, oldest first.

    Today is skipped: its export is still in progress. Each gap has type
    ('before', 'inside' or 'after' the exported range), start, end (ISO
    dates), days and estimated_records (local rows in the gap).
    """
    missing = sorted(
        day
        for day, count in local_counts.items()
        if count > 0 and day not in exported_days and day != today
    )
    first_exported = min(exported_days) if exported_days else None
    last_exported = max(exported_days) if exported_days else None

    runs: list[list[date]] = []
    for day in missing:
        # A run continues while no exported day separates it from the previous missing day.
        if runs and not any(runs[-1][-1] < exported < day for exported in exported_days):
            runs[-1].append(day)
        else:
            runs.append([day])

    gaps = []
    for run in runs:
        days = len(run)
        if days * 24 < min_gap_hours:
            continue
        if first_exported is not None and run[-1] < first_exported:
            gap_type = "before"
        elif last_exported is None or run[0] > last_exported:
            gap_type = "after"
        else:
            gap_type = "inside"
        gaps.append(
            {
                "type": gap_type,
                "start": run[0].isoformat(),
                "end": run[-1].isoformat(),
                "days": days,
                "estimated_records": sum(local_counts[day] for day in run),
            }
        )
    return gaps
