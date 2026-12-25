"""Every service returns a response dict, and a failed export fails the service call."""
import asyncio
from types import SimpleNamespace

import pytest

from custom_components.bigquery_export import _async_register_services
from custom_components.bigquery_export.const import DOMAIN
from homeassistant.exceptions import HomeAssistantError


class FakeServices:
    def __init__(self):
        self.handlers = {}
        self.calls = []

    def async_register(self, domain, name, handler, schema=None, supports_response=None):
        self.handlers[name] = handler

    async def async_call(self, domain, service, data):
        self.calls.append((domain, service, data))


class FakeExport:
    def __init__(self):
        self._last_export_count = 0
        self.last_error = None
        self.incremental_result = True
        self.gaps = []
        self.estimate = {
            "start_date": "2026-01-01", "end_date": "2026-01-02", "total_records": 10,
            "unique_entities": 2, "days_of_data": 2, "estimated_hours": 0.0,
            "recommended_chunk_days": 30, "estimated_size_gb": 0.0,
            "estimated_storage_cost": 0.0, "estimated_query_cost_monthly": 0.0,
        }
        self.backfill = {
            "total_records": 5, "years_completed": [2025], "years_failed": [],
            "duration_seconds": 60, "last_completed_year": 2025, "dry_run": False,
        }

    async def async_incremental_export(self):
        return self.incremental_result

    async def async_find_data_gaps(self, min_gap_hours):
        return self.gaps

    async def async_estimate_backfill(self, start_date, end_date):
        return self.estimate

    async def async_backfill_statistics(self, **kwargs):
        return self.backfill


@pytest.fixture
def env():
    export = FakeExport()
    hass = SimpleNamespace(services=FakeServices(), data={DOMAIN: {"e1": {"service": export}}})
    _async_register_services(hass)
    return hass, export


def _call(hass, name, **data):
    call = SimpleNamespace(data=data, return_response=True)
    return asyncio.run(hass.services.handlers[name](call))


def test_find_data_gaps_returns_the_gaps(env):
    hass, export = env
    export.gaps = [{"type": "after", "start": "2026-01-01", "end": "2026-01-02", "days": 2, "estimated_records": 7}]

    assert _call(hass, "find_data_gaps", min_gap_hours=4) == {"success": True, "count": 1, "gaps": export.gaps}


def test_find_data_gaps_reports_failure(env):
    hass, export = env
    export.gaps = None

    result = _call(hass, "find_data_gaps", min_gap_hours=4)

    assert result["success"] is False and result["error"]


def test_estimate_backfill_returns_the_estimate(env):
    hass, export = env

    result = _call(hass, "estimate_backfill", start_date="2026-01-01", end_date="2026-01-02")

    assert result["success"] is True
    assert result["total_records"] == 10


def test_backfill_statistics_returns_the_result(env):
    hass, export = env

    result = _call(hass, "backfill_statistics", start_year=2025)

    assert result["success"] is True
    assert result["total_records"] == 5


def test_backfill_statistics_with_failed_years_is_not_a_success(env):
    hass, export = env
    export.backfill = {**export.backfill, "years_failed": [2024]}

    assert _call(hass, "backfill_statistics", start_year=2024)["success"] is False


def test_incremental_export_returns_records(env):
    hass, export = env
    export._last_export_count = 42

    assert _call(hass, "incremental_export") == {"success": True, "records_exported": 42}


def test_failed_incremental_export_fails_the_service_call(env):
    hass, export = env
    export.incremental_result = False
    export.last_error = "BigQuery said no"

    with pytest.raises(HomeAssistantError, match="BigQuery said no"):
        _call(hass, "incremental_export")


def test_services_fail_clearly_when_nothing_is_set_up(env):
    hass, _ = env
    hass.data[DOMAIN].clear()

    for name in ("find_data_gaps", "estimate_backfill", "backfill_statistics"):
        data = {"start_date": "a", "end_date": "b"} if name == "estimate_backfill" else {}
        assert _call(hass, name, **data) == {"success": False, "error": "Export service not found"}
