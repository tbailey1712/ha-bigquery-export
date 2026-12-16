"""The export service uses the filters file when one is configured, else the options."""
from types import SimpleNamespace

import pytest

from custom_components.bigquery_export.const import FILTERING_MODE_EXCLUDE
from custom_components.bigquery_export.filters import (
    FilterConfig,
    FiltersFileError,
    resolve_filters_path,
)
from custom_components.bigquery_export.services import BigQueryExportService

OPTIONS = {
    "filtering_mode": "exclude",
    "allowed_entities": ["sensor.ui_*"],
    "denied_attributes": {"person.*": ["address"]},
}


def _service(tmp_path, options):
    svc = BigQueryExportService.__new__(BigQueryExportService)
    svc.hass = SimpleNamespace(config=SimpleNamespace(config_dir=str(tmp_path)))
    svc.config = {}
    svc.entry = SimpleNamespace(options=options)
    svc._file_filters = None
    return svc


def test_filters_come_from_options_without_a_file(tmp_path):
    svc = _service(tmp_path, OPTIONS)
    assert svc.load_filters_file() is None
    assert svc.effective_filters() == FilterConfig(
        FILTERING_MODE_EXCLUDE, ["sensor.ui_*"], {"person.*": ["address"]}, []
    )


def test_filters_file_wins_over_options(tmp_path):
    (tmp_path / "f.yaml").write_text("exclude_entities: ['image.*']\n")
    svc = _service(tmp_path, {**OPTIONS, "filters_file": "f.yaml"})
    svc.load_filters_file()
    assert svc.effective_filters() == FilterConfig(FILTERING_MODE_EXCLUDE, ["image.*"], {}, [])


def test_reload_picks_up_file_edits(tmp_path):
    f = tmp_path / "f.yaml"
    f.write_text("exclude_entities: ['image.*']\n")
    svc = _service(tmp_path, {"filters_file": "f.yaml"})
    svc.load_filters_file()
    f.write_text("exclude_entities: ['image.*', 'camera.*']\n")
    svc.load_filters_file()
    assert svc.effective_filters().entity_patterns == ["image.*", "camera.*"]


def test_failed_reload_keeps_previous_filters(tmp_path):
    f = tmp_path / "f.yaml"
    f.write_text("exclude_entities: ['image.*']\n")
    svc = _service(tmp_path, {"filters_file": "f.yaml"})
    svc.load_filters_file()
    f.write_text("exclude_entities: [broken\n")
    with pytest.raises(FiltersFileError):
        svc.load_filters_file()
    assert svc.effective_filters().entity_patterns == ["image.*"]


def test_clearing_the_option_returns_to_options(tmp_path):
    (tmp_path / "f.yaml").write_text("exclude_entities: ['image.*']\n")
    svc = _service(tmp_path, {**OPTIONS, "filters_file": "f.yaml"})
    svc.load_filters_file()
    svc.entry = SimpleNamespace(options=OPTIONS)
    svc.load_filters_file()
    assert svc.effective_filters().entity_patterns == ["sensor.ui_*"]


def test_filters_path_is_relative_to_config_dir(tmp_path):
    assert resolve_filters_path(str(tmp_path), "sub/f.yaml") == tmp_path.resolve() / "sub" / "f.yaml"


@pytest.mark.parametrize("name", ["../outside.yaml", "/etc/passwd"])
def test_filters_path_must_stay_inside_config_dir(tmp_path, name):
    with pytest.raises(FiltersFileError, match="inside"):
        resolve_filters_path(str(tmp_path), name)
