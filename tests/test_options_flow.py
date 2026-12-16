"""Options form: multiline fields, one parser, and the filters-file mode."""
from homeassistant.helpers import selector

from custom_components.bigquery_export.config_flow import build_options_schema, process_options_input
from custom_components.bigquery_export.filters import repaired_options

STORED = {
    "filtering_mode": "exclude",
    "allowed_entities": ["sensor.a_*", "light.b"],
    "denied_attributes": {"person.*": ["address"]},
    "denied_attributes_except": ["person.guest"],
}


def _fields(schema):
    return {str(k): (k, v) for k, v in schema.schema.items()}


def test_text_fields_are_multiline():
    fields = _fields(build_options_schema(STORED))
    for name in ("entity_filters", "denied_attributes", "denied_attributes_except"):
        sel = fields[name][1]
        assert isinstance(sel, selector.TextSelector), name
        assert sel.config["multiline"] is True, name


def test_form_shows_stored_values_one_per_line():
    fields = _fields(build_options_schema(STORED))
    shown = {name: key.description["suggested_value"] for name, (key, _) in fields.items()
             if key.description}
    assert shown["entity_filters"] == "sensor.a_*\nlight.b"
    assert shown["denied_attributes"] == "person.*:address"
    assert shown["denied_attributes_except"] == "person.guest"


def test_submitting_the_form_unchanged_keeps_the_stored_options():
    fields = _fields(build_options_schema(STORED))
    user_input = {"filtering_mode": "exclude", "filters_file": ""}
    for name in ("entity_filters", "denied_attributes", "denied_attributes_except"):
        user_input[name] = fields[name][0].description["suggested_value"]
    assert process_options_input(user_input, STORED) == {**STORED, "filters_file": ""}


def test_input_is_parsed_with_any_separator():
    out = process_options_input({
        "filtering_mode": "include",
        "entity_filters": "climate.*, sensor.temp_*\nlight.x",
        "denied_attributes": "device_tracker.*:latitude, device_tracker.*:longitude",
        "denied_attributes_except": "device_tracker.car; device_tracker.bike",
        "filters_file": " filters.yaml ",
    }, {})
    assert out == {
        "filtering_mode": "include",
        "allowed_entities": ["climate.*", "sensor.temp_*", "light.x"],
        "denied_attributes": {"device_tracker.*": ["latitude", "longitude"]},
        "denied_attributes_except": ["device_tracker.car", "device_tracker.bike"],
        "filters_file": "filters.yaml",
    }


def test_cleared_fields_store_empty_values():
    out = process_options_input({"filtering_mode": "exclude"}, STORED)
    assert out["allowed_entities"] == []
    assert out["denied_attributes"] == {}
    assert out["denied_attributes_except"] == []


def test_form_offers_only_the_file_field_when_a_filters_file_is_set():
    fields = _fields(build_options_schema({**STORED, "filters_file": "filters.yaml"}))
    assert list(fields) == ["filters_file"]


def test_file_managed_submit_keeps_the_stored_ui_filters():
    current = {**STORED, "filters_file": "filters.yaml"}
    assert process_options_input({"filters_file": "other.yaml"}, current) == {
        **STORED, "filters_file": "other.yaml",
    }


def test_options_keys_the_form_does_not_own_are_preserved():
    out = process_options_input({"filtering_mode": "exclude"}, {"export_events": True})
    assert out["export_events"] is True


# --- repair on load ------------------------------------------------------------

def test_repaired_options_fixes_collapsed_denied_attributes():
    options = {"allowed_entities": ["a.b"],
               "denied_attributes": {"person.*": ["latitude, person.*:longitude"]}}
    assert repaired_options(options) == {
        "allowed_entities": ["a.b"],
        "denied_attributes": {"person.*": ["latitude", "longitude"]},
    }


def test_repaired_options_is_none_when_nothing_to_fix():
    assert repaired_options(STORED) is None
    assert repaired_options({}) is None
