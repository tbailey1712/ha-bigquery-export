"""Memoized entity filter keeps include/exclude semantics."""
from custom_components.bigquery_export.const import FILTERING_MODE_EXCLUDE, FILTERING_MODE_INCLUDE
from custom_components.bigquery_export.services import _entity_export_filter


def test_exclude_mode_drops_matches_only():
    f = _entity_export_filter(FILTERING_MODE_EXCLUDE, ["sensor.firewall_*"])
    assert not f("sensor.firewall_wan")
    assert f("climate.thermostat_upstairs")
    assert not f("sensor.firewall_wan")  # cached answer is the same


def test_exclude_mode_without_patterns_exports_everything():
    assert _entity_export_filter(FILTERING_MODE_EXCLUDE, [])("sensor.anything")


def test_include_mode_keeps_matches_only():
    f = _entity_export_filter(FILTERING_MODE_INCLUDE, ["climate.*"])
    assert f("climate.thermostat_upstairs")
    assert not f("sensor.power")


def test_include_mode_without_patterns_exports_nothing():
    assert not _entity_export_filter(FILTERING_MODE_INCLUDE, [])("climate.x")
