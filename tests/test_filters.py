"""Filter parsing, repair, sanitizing and the optional filters file."""
import pytest

from custom_components.bigquery_export.const import (
    FILTERING_MODE_EXCLUDE,
    FILTERING_MODE_INCLUDE,
)
from custom_components.bigquery_export.filters import (
    FilterConfig,
    FiltersFileError,
    filters_from_options,
    format_denied_attributes,
    load_filters_file,
    parse_denied_attributes,
    parse_pattern_list,
    repair_denied_attributes,
)
from custom_components.bigquery_export.utils import sanitize_attributes

# The value the single-line form stored on the reference install (2026-12-13).
BROKEN_STORED = {
    "device_tracker.*": [
        "latitude, device_tracker.*:longitude, device_tracker.*:gps_accuracy, "
        "person.*:latitude, person.*:longitude, person.*:address, "
        "alarm_control_panel.*:*, lock.*:*"
    ]
}
REPAIRED = {
    "device_tracker.*": ["latitude", "longitude", "gps_accuracy"],
    "person.*": ["latitude", "longitude", "address"],
    "alarm_control_panel.*": ["*"],
    "lock.*": ["*"],
}


# --- pattern lists -------------------------------------------------------------

def test_pattern_list_splits_on_newlines():
    assert parse_pattern_list("sensor.a_*\nlight.b\n") == ["sensor.a_*", "light.b"]


def test_pattern_list_splits_on_commas_and_semicolons():
    assert parse_pattern_list("sensor.a_*, light.b; switch.c") == ["sensor.a_*", "light.b", "switch.c"]


def test_pattern_list_splits_mixed_separators_on_every_line():
    assert parse_pattern_list("sensor.a_*, light.b\nswitch.c;fan.d") == [
        "sensor.a_*", "light.b", "switch.c", "fan.d",
    ]


def test_pattern_list_drops_blanks_and_duplicates_keeping_order():
    assert parse_pattern_list("b.x\n\n a.y ,b.x,,") == ["b.x", "a.y"]


def test_pattern_list_of_empty_text_is_empty():
    assert parse_pattern_list("  \n") == []


# --- denied attributes ---------------------------------------------------------

def test_denied_attributes_one_pair_per_line():
    assert parse_denied_attributes("device_tracker.*:latitude\nperson.*:address") == {
        "device_tracker.*": ["latitude"],
        "person.*": ["address"],
    }


def test_denied_attributes_comma_separated_pairs():
    text = "device_tracker.*:latitude, device_tracker.*:longitude, person.*:address"
    assert parse_denied_attributes(text) == {
        "device_tracker.*": ["latitude", "longitude"],
        "person.*": ["address"],
    }


def test_denied_attributes_bare_attribute_continues_previous_pattern():
    assert parse_denied_attributes("device_tracker.*: latitude, longitude; gps_accuracy") == {
        "device_tracker.*": ["latitude", "longitude", "gps_accuracy"],
    }


def test_denied_attributes_ignores_bare_attribute_with_no_pattern():
    assert parse_denied_attributes("latitude\nperson.*:address") == {"person.*": ["address"]}


def test_denied_attributes_deduplicates():
    assert parse_denied_attributes("a.*:x\na.*:x, a.*:y") == {"a.*": ["x", "y"]}


def test_denied_attributes_round_trip_through_form_text():
    assert parse_denied_attributes(format_denied_attributes(REPAIRED)) == REPAIRED


# --- repair of values stored by the single-line form ---------------------------

def test_repair_reparses_collapsed_entry():
    repaired, changed = repair_denied_attributes(BROKEN_STORED)
    assert changed
    assert repaired == REPAIRED


def test_repair_leaves_clean_value_alone():
    repaired, changed = repair_denied_attributes(REPAIRED)
    assert not changed
    assert repaired == REPAIRED


def test_repair_accepts_string_instead_of_list():
    repaired, changed = repair_denied_attributes({"person.*": "latitude, longitude"})
    assert changed
    assert repaired == {"person.*": ["latitude", "longitude"]}


# --- sanitizing ----------------------------------------------------------------

def test_sanitize_removes_denied_attributes():
    attrs = {"latitude": 1.0, "longitude": 2.0, "source_type": "gps"}
    assert sanitize_attributes("device_tracker.phone", attrs, REPAIRED) == {"source_type": "gps"}


def test_sanitize_skips_excepted_entities():
    attrs = {"latitude": 1.0, "source_type": "gps"}
    out = sanitize_attributes(
        "device_tracker.the_car", attrs, REPAIRED, ["device_tracker.the_car"]
    )
    assert out == attrs


def test_sanitize_exception_patterns_are_globs():
    attrs = {"latitude": 1.0}
    assert sanitize_attributes("device_tracker.car_1", attrs, REPAIRED, ["device_tracker.car_*"]) == attrs
    assert sanitize_attributes("device_tracker.phone", attrs, REPAIRED, ["device_tracker.car_*"]) == {}


def test_sanitize_star_removes_every_attribute():
    assert sanitize_attributes("lock.front", {"code": 1, "friendly_name": "Front"}, REPAIRED) == {}


def test_sanitize_attribute_globs():
    out = sanitize_attributes("sensor.x", {"gps_lat": 1, "gps_lon": 2, "unit": "m"}, {"sensor.*": ["gps_*"]})
    assert out == {"unit": "m"}


def test_sanitize_does_not_mutate_input():
    attrs = {"latitude": 1.0}
    sanitize_attributes("device_tracker.phone", attrs, REPAIRED)
    assert attrs == {"latitude": 1.0}


# --- filters from options ------------------------------------------------------

def test_filters_from_options_defaults():
    f = filters_from_options({})
    assert f == FilterConfig(FILTERING_MODE_EXCLUDE, [], {}, [])


def test_filters_from_options_reads_all_keys():
    f = filters_from_options({
        "filtering_mode": "include",
        "allowed_entities": ["climate.*"],
        "denied_attributes": {"person.*": ["address"]},
        "denied_attributes_except": ["person.guest"],
    })
    assert f == FilterConfig(FILTERING_MODE_INCLUDE, ["climate.*"], {"person.*": ["address"]}, ["person.guest"])


# --- filters file --------------------------------------------------------------

def _write(tmp_path, text):
    p = tmp_path / "bigquery_export_filters.yaml"
    p.write_text(text)
    return p


def test_filters_file_exclude(tmp_path):
    p = _write(tmp_path, """
exclude_entities:
  - "image.*"
  - sensor.car_windows
deny_attributes:
  "device_tracker.*": [latitude, longitude]
  "person.*": address
deny_attributes_except:
  - device_tracker.car_location
""")
    assert load_filters_file(p) == FilterConfig(
        FILTERING_MODE_EXCLUDE,
        ["image.*", "sensor.car_windows"],
        {"device_tracker.*": ["latitude", "longitude"], "person.*": ["address"]},
        ["device_tracker.car_location"],
    )


def test_filters_file_include(tmp_path):
    p = _write(tmp_path, "include_entities: ['climate.*']\n")
    assert load_filters_file(p) == FilterConfig(FILTERING_MODE_INCLUDE, ["climate.*"], {}, [])


def test_filters_file_empty_means_export_everything(tmp_path):
    assert load_filters_file(_write(tmp_path, "")) == FilterConfig(FILTERING_MODE_EXCLUDE, [], {}, [])


@pytest.mark.parametrize("text, message", [
    ("exclude_entities: [a.b]\ninclude_entities: [c.d]\n", "both"),
    ("exclude_entitys: [a.b]\n", "exclude_entitys"),
    ("exclude_entities: a.b\n", "exclude_entities"),
    ("deny_attributes: [latitude]\n", "deny_attributes"),
    ("- a.b\n", "mapping"),
    ("exclude_entities: [a.b\n", "YAML"),
])
def test_filters_file_rejects_bad_content(tmp_path, text, message):
    with pytest.raises(FiltersFileError, match=message):
        load_filters_file(_write(tmp_path, text))


def test_filters_file_missing(tmp_path):
    with pytest.raises(FiltersFileError, match="not found"):
        load_filters_file(tmp_path / "nope.yaml")
