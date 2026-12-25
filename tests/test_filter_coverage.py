"""Entity filters apply to every export path: states, events and statistics."""
import json
from types import SimpleNamespace

from custom_components.bigquery_export.services import (
    _entity_export_filter,
    build_statistics_rows,
    convert_event_to_timeline_record,
)

TS = "2026-10-22T06:45:00+00:00"


def _event(entity_id, event_type="automation_triggered"):
    return SimpleNamespace(
        event_id=1,
        event_type=event_type,
        event_data=json.dumps({"entity_id": entity_id, "name": "x"}),
        time_fired=1_800_000_000.0,
        context_id_bin=None,
        context_user_id_bin=None,
    )


def _stat(statistic_id):
    return SimpleNamespace(
        statistic_id=statistic_id, start_ts=1_800_000_000.0, created_ts=None, last_reset_ts=None,
        mean=1.0, min=0.0, max=2.0, sum=None, state=None, source="recorder",
        unit_of_measurement="W", has_mean=1, has_sum=0, friendly_name=None,
    )


def test_excluded_entity_event_is_not_exported():
    should_export = _entity_export_filter("exclude", ["automation.secret_*"])

    assert convert_event_to_timeline_record(_event("automation.secret_door"), None, TS, should_export) is None
    kept = convert_event_to_timeline_record(_event("automation.morning"), None, TS, should_export)
    assert kept["entity_id"] == "automation.morning"


def test_include_mode_exports_only_listed_entity_events():
    should_export = _entity_export_filter("include", ["automation.morning"])

    assert convert_event_to_timeline_record(_event("automation.other"), None, TS, should_export) is None
    assert convert_event_to_timeline_record(_event("automation.morning"), None, TS, should_export) is not None


def test_events_export_unfiltered_without_a_filter_argument():
    assert convert_event_to_timeline_record(_event("automation.any"), None, TS) is not None


def test_excluded_entity_statistics_are_not_exported():
    should_export = _entity_export_filter("exclude", ["sensor.secret_*"])

    rows = build_statistics_rows(
        [_stat("sensor.secret_power"), _stat("sensor.kitchen_power")], should_export, TS, "batch"
    )

    assert [r["statistic_id"] for r in rows] == ["sensor.kitchen_power"]


def test_include_mode_exports_only_listed_statistics():
    should_export = _entity_export_filter("include", ["sensor.kitchen_*"])

    rows = build_statistics_rows(
        [_stat("sensor.secret_power"), _stat("sensor.kitchen_power"), _stat("energy:external")],
        should_export, TS, "batch",
    )

    assert [r["statistic_id"] for r in rows] == ["sensor.kitchen_power"]
