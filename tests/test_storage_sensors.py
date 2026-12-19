"""Storage sensors: one entity per headline number, fed from one stats dict."""
import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace

from custom_components.bigquery_export.services import BigQueryExportService
from custom_components.bigquery_export.storage_sensors import (
    STORAGE_SENSORS,
    StorageStatSensor,
    build_storage_sensors,
)
from custom_components.bigquery_export.storage_stats import GIB, TIB, build_stats
from datetime import date

ENTRY = SimpleNamespace(entry_id="e1")


def _stats(query_usage={"jobs": 10, "bytes_billed": TIB // 4}, errors=None):
    stats = build_stats(
        tables=[
            {
                "name": "sensor_data",
                "rows": 1000,
                "active_logical_bytes": 60 * GIB,
                "long_term_logical_bytes": 8 * GIB,
                "active_physical_bytes": 3 * GIB,
                "long_term_physical_bytes": GIB,
            }
        ],
        billing_model=None,
        partitions=[
            {"partition_id": f"202612{d:02d}", "total_rows": 100, "total_logical_bytes": GIB // 7}
            for d in range(5, 19)
        ],
        richness={
            "day": date(2026, 12, 18), "total_rows": 200, "with_attributes": 150,
            "attribute_only": 50, "entities": 12, "avg_attribute_bytes": 268.0,
            "avg_attribute_keys": 6.13,
        },
        query_usage=query_usage,
        today=date(2026, 12, 19),
        errors=errors or {},
    )
    stats["updated"] = "2026-12-19T15:00:00+00:00"
    return stats


def _sensors(stats=None):
    sensors = {s.key: s for s in build_storage_sensors(ENTRY)}
    if stats is not None:
        for sensor in sensors.values():
            sensor.set_stats(stats)
    return sensors


def test_one_sensor_per_description_with_stable_unique_ids():
    sensors = build_storage_sensors(ENTRY)
    assert len(sensors) == len(STORAGE_SENSORS) == 8
    ids = [s.unique_id for s in sensors]
    assert len(set(ids)) == 8
    assert "e1_storage_history" in ids


def test_sensors_are_unknown_before_the_first_refresh():
    sensors = _sensors()
    assert all(s.native_value is None for s in sensors.values())
    assert sensors["storage_history"].extra_state_attributes == {}


def test_history_sensor_reports_weeks():
    s = _sensors(_stats())["storage_history"]
    assert s.native_value == 2.0
    assert s.native_unit_of_measurement == "weeks"
    assert s.extra_state_attributes["oldest_date"] == "2026-12-05"
    assert s.extra_state_attributes["updated"] == "2026-12-19T15:00:00+00:00"


def test_size_sensor_reports_gib_with_table_breakdown():
    s = _sensors(_stats())["storage_size"]
    assert s.native_value == 68.0
    assert s.native_unit_of_measurement == "GiB"
    attrs = s.extra_state_attributes
    assert attrs["physical_gib"] == 4.0
    assert attrs["billing_model"] == "LOGICAL"
    assert attrs["tables"] == [
        {"name": "sensor_data", "rows": 1000, "logical_gib": 68.0, "physical_gib": 4.0}
    ]


def test_growth_sensor_reports_gib_per_week():
    s = _sensors(_stats())["storage_growth"]
    assert s.native_value == 1.0
    assert s.native_unit_of_measurement == "GiB/week"
    assert s.extra_state_attributes["rows_per_day"] == 100
    assert s.extra_state_attributes["row_growth_pct"] == 0.0


def test_rows_sensor_reports_total_rows():
    assert _sensors(_stats())["storage_rows"].native_value == 1400


def test_richness_sensor_reports_average_attributes_per_row():
    s = _sensors(_stats())["attribute_richness"]
    assert s.native_value == 6.1
    assert s.native_unit_of_measurement == "attributes/row"
    assert s.extra_state_attributes["attribute_rows_pct"] == 75.0
    assert s.extra_state_attributes["attribute_only_rows_pct"] == 25.0
    assert s.extra_state_attributes["day"] == "2026-12-18"


def test_free_tier_sensors_report_percent_used():
    sensors = _sensors(_stats())
    assert sensors["free_storage"].native_value == 680.0
    assert sensors["free_storage"].extra_state_attributes["free_gib"] == 10.0
    assert sensors["free_query"].native_value == 25.0
    assert sensors["free_query"].extra_state_attributes["billed_gib"] == 256.0


def test_free_query_sensor_explains_a_missing_permission():
    stats = _stats(query_usage=None, errors={"query_usage": "Access Denied"})
    s = _sensors(stats)["free_query"]
    assert s.native_value is None
    assert s.extra_state_attributes["error"] == "Access Denied"


def test_cost_sensor_reports_usd_and_the_cheaper_billing_model():
    s = _sensors(_stats())["monthly_cost"]
    assert s.native_value == 1.08
    assert s.native_unit_of_measurement == "USD"
    attrs = s.extra_state_attributes
    assert attrs["storage_cost_physical"] == 0.0
    assert attrs["cheaper_billing_model"] == "PHYSICAL"
    assert attrs["billing_model_saving"] == 1.08


class _Hass:
    async def async_add_executor_job(self, func, *args):
        return func(*args)


def test_service_collects_stats_with_its_client_and_table(monkeypatch):
    seen = {}

    def fake_collect(client, project, dataset, table, now):
        seen.update(client=client, project=project, dataset=dataset, table=table, now=now)
        return {"total_rows": 5}

    monkeypatch.setattr(
        "custom_components.bigquery_export.services.collect_storage_stats", fake_collect
    )
    svc = BigQueryExportService.__new__(BigQueryExportService)
    svc.hass = _Hass()
    svc.config = {"project_id": "proj", "dataset_id": "ds"}
    svc._client = object()

    assert asyncio.run(svc.async_collect_storage_stats()) == {"total_rows": 5}
    assert (seen["project"], seen["dataset"], seen["table"]) == ("proj", "ds", "sensor_data")
    assert seen["client"] is svc._client
    assert seen["now"].tzinfo is not None


def test_refresh_publishes_collected_stats_to_every_storage_sensor():
    from custom_components.bigquery_export.const import DOMAIN
    from custom_components.bigquery_export.sensor import async_refresh_storage_sensors

    stats = _stats()
    published = []

    class _Sensor:
        async def async_update_data(self, data):
            published.append(data)

    class _Service:
        async def async_collect_storage_stats(self):
            return stats

    hass = SimpleNamespace(
        data={DOMAIN: {"e1": {"service": _Service(), "sensors": {"storage": [_Sensor(), _Sensor()]}}}}
    )
    assert asyncio.run(async_refresh_storage_sensors(hass, "e1")) is stats
    assert published == [stats, stats]
