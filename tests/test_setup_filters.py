"""Startup: repair collapsed options once, then load the filters file."""
import asyncio
from types import SimpleNamespace

import pytest

from custom_components.bigquery_export import _async_prepare_filters, _async_reload_filters
from custom_components.bigquery_export.const import DOMAIN
from custom_components.bigquery_export.filters import FiltersFileError
from custom_components.bigquery_export.services import BigQueryExportService
from homeassistant.exceptions import HomeAssistantError


class FakeHass:
    def __init__(self, tmp_path):
        self.config = SimpleNamespace(config_dir=str(tmp_path))
        self.updates = []
        self.data = {}
        self.config_entries = SimpleNamespace(async_update_entry=self._update)

    def _update(self, entry, *, options):
        self.updates.append(options)
        entry.options = options

    async def async_add_executor_job(self, func, *args):
        return func(*args)


def _setup(tmp_path, options):
    hass = FakeHass(tmp_path)
    entry = SimpleNamespace(options=options, entry_id="e1")
    svc = BigQueryExportService.__new__(BigQueryExportService)
    svc.hass, svc.config, svc.entry, svc._file_filters = hass, {}, entry, None
    hass.data[DOMAIN] = {"e1": {"service": svc}}
    return hass, entry, svc


def test_startup_repairs_collapsed_denied_attributes(tmp_path):
    hass, entry, svc = _setup(tmp_path, {"denied_attributes": {"person.*": ["latitude, person.*:longitude"]}})
    asyncio.run(_async_prepare_filters(hass, entry, svc))
    assert hass.updates == [{"denied_attributes": {"person.*": ["latitude", "longitude"]}}]
    assert svc.effective_filters().denied_attributes == {"person.*": ["latitude", "longitude"]}


def test_startup_leaves_clean_options_untouched(tmp_path):
    hass, entry, svc = _setup(tmp_path, {"denied_attributes": {"person.*": ["latitude"]}})
    asyncio.run(_async_prepare_filters(hass, entry, svc))
    assert hass.updates == []


def test_startup_loads_the_filters_file(tmp_path):
    (tmp_path / "f.yaml").write_text("exclude_entities: ['image.*']\n")
    hass, entry, svc = _setup(tmp_path, {"filters_file": "f.yaml"})
    asyncio.run(_async_prepare_filters(hass, entry, svc))
    assert svc.effective_filters().entity_patterns == ["image.*"]


def test_startup_fails_when_the_filters_file_is_unusable(tmp_path):
    hass, entry, svc = _setup(tmp_path, {"filters_file": "missing.yaml"})
    with pytest.raises(FiltersFileError):
        asyncio.run(_async_prepare_filters(hass, entry, svc))


def test_reload_reports_what_was_loaded(tmp_path):
    f = tmp_path / "f.yaml"
    f.write_text("exclude_entities: ['image.*']\n")
    hass, entry, svc = _setup(tmp_path, {"filters_file": "f.yaml"})
    asyncio.run(_async_prepare_filters(hass, entry, svc))
    f.write_text("exclude_entities: ['image.*', 'camera.*']\ndeny_attributes: {'person.*': [address]}\n")
    result = asyncio.run(_async_reload_filters(hass))
    assert result == {
        "source": "f.yaml",
        "filtering_mode": "exclude",
        "entity_patterns": 2,
        "attribute_rules": 1,
        "attribute_exceptions": 0,
    }
    assert svc.effective_filters().entity_patterns == ["image.*", "camera.*"]


def test_reload_without_a_file_reports_options_as_source(tmp_path):
    hass, entry, svc = _setup(tmp_path, {"allowed_entities": ["a.b"]})
    assert asyncio.run(_async_reload_filters(hass))["source"] == "options"


def test_reload_error_is_reported_and_previous_filters_stay(tmp_path):
    f = tmp_path / "f.yaml"
    f.write_text("exclude_entities: ['image.*']\n")
    hass, entry, svc = _setup(tmp_path, {"filters_file": "f.yaml"})
    asyncio.run(_async_prepare_filters(hass, entry, svc))
    f.write_text("nonsense: true\n")
    with pytest.raises(HomeAssistantError, match="nonsense"):
        asyncio.run(_async_reload_filters(hass))
    assert svc.effective_filters().entity_patterns == ["image.*"]
