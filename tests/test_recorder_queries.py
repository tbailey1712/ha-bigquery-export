"""Recorder queries must run on every database backend Home Assistant supports."""
import pytest
from sqlalchemy import create_engine, text

from custom_components.bigquery_export.recorder_queries import (
    events_query,
    hex_id,
    states_query,
)

SCHEMA = [
    "CREATE TABLE event_types (event_type_id INTEGER PRIMARY KEY, event_type TEXT)",
    "CREATE TABLE event_data (data_id INTEGER PRIMARY KEY, shared_data TEXT)",
    "CREATE TABLE events (event_id INTEGER PRIMARY KEY, event_type_id INTEGER, data_id INTEGER,"
    " time_fired_ts REAL, context_id_bin BLOB, context_user_id_bin BLOB)",
    "CREATE TABLE states_meta (metadata_id INTEGER PRIMARY KEY, entity_id TEXT)",
    "CREATE TABLE state_attributes (attributes_id INTEGER PRIMARY KEY, shared_attrs TEXT)",
    "CREATE TABLE states (state_id INTEGER PRIMARY KEY, state TEXT, last_updated_ts REAL,"
    " last_changed_ts REAL, last_reported_ts REAL, context_id_bin BLOB,"
    " context_user_id_bin BLOB, metadata_id INTEGER, attributes_id INTEGER)",
]


@pytest.fixture
def conn():
    engine = create_engine("sqlite://")
    with engine.connect() as connection:
        for ddl in SCHEMA:
            connection.execute(text(ddl))
        connection.execute(text(
            "INSERT INTO event_types VALUES (1, 'automation_triggered'), (2, 'call_service'),"
            " (3, 'script_started')"
        ))
        connection.execute(text("INSERT INTO event_data VALUES (1, '{\"entity_id\": \"automation.a\"}')"))
        connection.execute(
            text("INSERT INTO events VALUES (1, 1, 1, 100.0, :ctx, NULL), (2, 2, 1, 110.0, NULL, NULL),"
                 " (3, 3, 1, 120.0, NULL, NULL), (4, 1, 1, 500.0, NULL, NULL)"),
            {"ctx": b"\x01\xab"},
        )
        connection.execute(text("INSERT INTO states_meta VALUES (7, 'sensor.a')"))
        connection.execute(text("INSERT INTO state_attributes VALUES (9, '{\"unit\": \"W\"}')"))
        connection.execute(
            text("INSERT INTO states VALUES (1, '5', 100.5, 100.5, NULL, :ctx, :user, 7, 9),"
                 " (2, '6', 300.0, 300.0, NULL, NULL, NULL, 7, NULL)"),
            {"ctx": b"\xff\x00", "user": b"\x0a"},
        )
        yield connection


def test_events_query_returns_only_requested_types_in_window(conn):
    rows = conn.execute(
        events_query(),
        {"start_ts": 0.0, "end_ts": 200.0, "event_types": ["automation_triggered", "script_started"]},
    ).fetchall()

    assert [(r.event_id, r.event_type) for r in rows] == [
        (1, "automation_triggered"),
        (3, "script_started"),
    ]
    assert rows[0].event_data == '{"entity_id": "automation.a"}'
    assert rows[0].time_fired == 100.0


def test_events_query_returns_binary_context_ids(conn):
    rows = conn.execute(
        events_query(), {"start_ts": 0.0, "end_ts": 200.0, "event_types": ["automation_triggered"]}
    ).fetchall()

    assert hex_id(rows[0].context_id_bin) == "01ab"
    assert hex_id(rows[0].context_user_id_bin) is None


def test_states_query_returns_rows_in_window_with_context(conn):
    rows = conn.execute(states_query("sqlite"), {"start_ts": 0.0, "end_ts": 200.0}).fetchall()

    assert len(rows) == 1
    row = rows[0]
    assert (row.entity_id, row.state, row.last_updated_ts) == ("sensor.a", "5", 100.5)
    assert row.attributes == '{"unit": "W"}'
    assert hex_id(row.context_id_bin) == "ff00"
    assert hex_id(row.context_user_id_bin) == "0a"


def test_states_query_hints_the_time_index_only_on_mysql_family():
    assert "FORCE INDEX" not in str(states_query("sqlite"))
    assert "FORCE INDEX" not in str(states_query("postgresql"))
    assert "FORCE INDEX (ix_states_last_updated_ts)" in str(states_query("mysql"))
    assert "FORCE INDEX (ix_states_last_updated_ts)" in str(states_query("mariadb"))


def test_hex_id_handles_missing_and_memoryview():
    assert hex_id(None) is None
    assert hex_id(b"") is None
    assert hex_id(memoryview(b"\x01\xab")) == "01ab"
