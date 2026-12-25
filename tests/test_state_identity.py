"""State rows are identified by (entity_id, last_updated), not last_changed.

Attribute-only updates (e.g. a climate entity's hvac_action changing while the
state stays 'heat') keep the same last_changed. They must each become a row.
"""
from datetime import datetime, timezone
from types import SimpleNamespace

from custom_components.bigquery_export.bigquery_ops import (
    build_merge_query,
    partition_dates_for,
)
from custom_components.bigquery_export.services import _build_state_record

LAST_CHANGED_TS = datetime(2026, 10, 21, 21, 28, 3, tzinfo=timezone.utc).timestamp()


def _row(last_updated_ts, context_id_bin=None, context_user_id_bin=None):
    return SimpleNamespace(
        entity_id="climate.thermostat_upstairs",
        state="heat",
        last_changed_ts=LAST_CHANGED_TS,
        last_updated_ts=last_updated_ts,
        context_id_bin=context_id_bin,
        context_user_id_bin=context_user_id_bin,
    )


def _record(last_updated_ts, hvac_action, **row_fields):
    lc = datetime.fromtimestamp(LAST_CHANGED_TS, tz=timezone.utc)
    lu = datetime.fromtimestamp(last_updated_ts, tz=timezone.utc)
    return _build_state_record(
        row=_row(last_updated_ts, **row_fields),
        attributes={"hvac_action": hvac_action},
        last_changed_iso=lc.isoformat(),
        last_updated_iso=lu.isoformat(),
        domain="climate",
        friendly_name="Upstairs",
        unit_of_measurement=None,
        entity_metadata={"area_id": None, "area_name": None, "labels": None},
        time_features={},
        domain_features={},
        cyclic_time={},
        occupancy_score=None,
        occupancy_confidence=None,
        export_timestamp="2026-10-22T06:45:00+00:00",
    )


def _merge(**kwargs):
    return build_merge_query("my-project", "ha_data", "sensor_data", "my-project", "ha_data", "temp_x", **kwargs)


def test_attribute_only_updates_get_distinct_record_ids():
    a = _record(LAST_CHANGED_TS + 600, "heating")
    b = _record(LAST_CHANGED_TS + 1200, "idle")
    assert a["last_changed"] == b["last_changed"]
    assert a["record_id"] != b["record_id"]


def test_record_id_keeps_subsecond_precision():
    a = _record(LAST_CHANGED_TS + 600.25, "heating")
    b = _record(LAST_CHANGED_TS + 600.75, "fan")
    assert a["record_id"] != b["record_id"]


def test_merge_dedups_staging_on_last_updated_not_last_changed():
    # Two attribute-only updates in one export window must both survive QUALIFY
    sql = _merge()
    assert "PARTITION BY entity_id, last_updated, record_type" in sql
    assert "PARTITION BY entity_id, last_changed" not in sql


def test_merge_matches_on_last_updated_and_never_updates():
    # A later window re-exporting an overlapping row must not overwrite or
    # collapse earlier snapshots: match on last_updated, insert-only
    sql = _merge()
    assert "target.last_updated = source.last_updated" in sql
    assert "target.last_changed = source.last_changed" not in sql
    assert "record_type" in sql.split("ON target.", 1)[1]
    assert "WHEN MATCHED" not in sql
    assert "UPDATE SET" not in sql
    assert "WHEN NOT MATCHED THEN" in sql


def test_partition_dates_come_from_staged_rows():
    # last_changed can be weeks older than the export window
    rows = [
        {"last_changed": "2026-09-30T23:59:59+00:00"},
        {"last_changed": "2026-10-22T01:00:00.123456+00:00"},
        {"last_changed": "2026-10-22T02:00:00+00:00"},
        {"last_changed": None},
    ]
    dates = partition_dates_for(rows)
    assert dates == ["2026-09-30", "2026-10-22"]
    sql = _merge(partition_dates=dates)
    assert "DATE(target.last_changed) IN ('2026-09-30', '2026-10-22')" in sql


def test_no_partition_filter_without_dates():
    assert "DATE(target.last_changed)" not in _merge()


def test_partition_dates_are_validated():
    import pytest

    with pytest.raises(ValueError):
        _merge(partition_dates=["2026-10-22'; DROP TABLE x; --"])


def test_state_record_carries_context_ids_from_binary_columns():
    record = _record(LAST_CHANGED_TS, "heating", context_id_bin=b"\x01\xab", context_user_id_bin=None)
    assert record["context_id"] == "01ab"
    assert record["context_user_id"] is None
