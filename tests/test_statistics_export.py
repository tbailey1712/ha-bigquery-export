"""Statistics export: own hour-aligned window, true UTC, idempotent MERGE."""
import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from custom_components.bigquery_export.bigquery_ops import build_statistics_merge_query
from custom_components.bigquery_export.services import (
    BigQueryExportService,
    _build_statistics_row,
    statistics_window,
)

UTC = timezone.utc


def test_hourly_run_exports_the_hour_ha_just_compiled():
    # Run at 14:45, previous run 13:45. HA wrote start_ts=13:00 at ~14:00:10.
    # The old window [13:44, 14:45) on start_ts missed it (and every other hour).
    start, end = statistics_window(
        datetime(2026, 10, 29, 13, 44, tzinfo=UTC), datetime(2026, 10, 29, 14, 45, tzinfo=UTC)
    )
    assert start <= datetime(2026, 10, 29, 13, 0, tzinfo=UTC) < end
    assert end == datetime(2026, 10, 29, 14, 0, tzinfo=UTC)  # 14:00 not compiled yet
    assert end - start >= timedelta(hours=6)


def test_long_states_window_is_fully_covered():
    # After downtime the states window is long; statistics must cover all of it
    start, end = statistics_window(
        datetime(2026, 10, 27, 3, 44, tzinfo=UTC), datetime(2026, 10, 29, 14, 45, tzinfo=UTC)
    )
    assert start == datetime(2026, 10, 27, 3, 0, tzinfo=UTC)


def test_consecutive_chunks_leave_no_gap():
    # Backfill chunks share an unaligned boundary; hour-aligned ends must meet
    boundary = datetime(2026, 10, 23, 1, 25, 3, tzinfo=UTC)
    _, older_end = statistics_window(boundary - timedelta(days=7), boundary)
    newer_start, _ = statistics_window(boundary, boundary + timedelta(days=7))
    assert older_end == newer_start


def _stat_row(start_ts, **kw):
    base = dict(
        statistic_id="sensor.house_main_energy", start_ts=start_ts, created_ts=start_ts + 3610.5,
        last_reset_ts=None, mean=None, min=None, max=None, sum=1234.5, state=99.0,
        source="recorder", unit_of_measurement="kWh", has_mean=0, has_sum=1, friendly_name="Main",
    )
    base.update(kw)
    return SimpleNamespace(**base)


def test_dst_fall_back_hours_stay_distinct_and_utc():
    # 2026-11-01 01:00 CDT and 01:00 CST are different UTC hours
    cdt = datetime(2026, 11, 1, 6, 0, tzinfo=UTC).timestamp()
    cst = datetime(2026, 11, 1, 7, 0, tzinfo=UTC).timestamp()
    a = _build_statistics_row(_stat_row(cdt), "x", "b")
    b = _build_statistics_row(_stat_row(cst), "x", "b")
    assert a["start_ts"] == "2026-11-01T06:00:00+00:00"
    assert b["start_ts"] == "2026-11-01T07:00:00+00:00"
    assert a["record_id"] == f"sensor.house_main_energy_{int(cdt)}"


def test_row_carries_created_ts_and_utc_last_reset():
    ts = datetime(2026, 10, 29, 13, 0, tzinfo=UTC).timestamp()
    row = _build_statistics_row(_stat_row(ts, last_reset_ts=ts - 86400), "x", "b")
    assert row["created_ts"] == "2026-10-29T14:00:10.500000+00:00"
    assert row["last_reset_ts"] == "2026-10-28T13:00:00+00:00"
    assert row["domain"] == "sensor" and row["entity_id"] == "sensor.house_main_energy"
    assert row["has_sum"] is True and row["has_mean"] is False


def test_external_statistic_has_no_entity():
    row = _build_statistics_row(_stat_row(0, statistic_id="opower:elec_cost"), "x", "b")
    assert row["entity_id"] is None and row["domain"] is None


def _merge(**kw):
    args = dict(partition_start="2026-10-28", partition_end="2026-10-29")
    args.update(kw)
    return build_statistics_merge_query(
        "my-project", "ha_data", "statistics_data", "my-project", "ha_data", "temp_statistics_1", **args
    )


def test_statistics_merge_is_keyed_on_record_id_with_partition_filter():
    sql = _merge()
    assert "ON target.record_id = source.record_id" in sql
    assert "DATE(target.start_ts) BETWEEN '2026-10-28' AND '2026-10-29'" in sql
    assert "PARTITION BY record_id" in sql
    # matched rows are rewritten (repairs Chicago-labelled start_ts), never the key
    update = sql.split("UPDATE SET", 1)[1].split("WHEN NOT MATCHED", 1)[0]
    assert "start_ts = source.start_ts" in update
    assert "record_id =" not in update


def test_statistics_merge_validates_dates():
    with pytest.raises(ValueError):
        _merge(partition_end="2026-10-29' OR TRUE --")


def test_export_statistics_loads_at_most_seven_days_at_a_time():
    svc = BigQueryExportService.__new__(BigQueryExportService)
    windows = []

    def export_window(start, end):
        windows.append((start, end))
        return 10

    async def run_in_executor(fn, *args):
        return fn(*args)

    svc._export_statistics_window = export_window
    svc.hass = SimpleNamespace(async_add_executor_job=run_in_executor)
    start = datetime(2026, 1, 1, tzinfo=UTC)
    total = asyncio.run(svc.async_export_statistics(start, start + timedelta(days=20)))
    assert total == 30
    assert [e - s for s, e in windows] == [timedelta(days=7), timedelta(days=7), timedelta(days=6)]
    assert windows[0][0] == start and windows[-1][1] == start + timedelta(days=20)
