"""SQL run against the Home Assistant recorder database.

Kept free of backend-specific functions so the same statements run on
SQLite, MariaDB/MySQL and PostgreSQL. Context ids are selected as raw
bytes and converted with hex_id, because HEX() does not exist everywhere.
"""
from __future__ import annotations

from sqlalchemy import bindparam, text
from sqlalchemy.sql.elements import TextClause

_MYSQL_FAMILY = ("mysql", "mariadb")


def hex_id(value: bytes | memoryview | None) -> str | None:
    """Return a binary context id as lower-case hex, or None when absent."""
    if not value:
        return None
    return bytes(value).hex()


def events_query() -> TextClause:
    """Events of the given types fired in [start_ts, end_ts), oldest first.

    Parameters: start_ts, end_ts (epoch seconds), event_types (list of str).
    """
    return text(
        """
        SELECT
            e.event_id,
            et.event_type,
            ed.shared_data AS event_data,
            e.time_fired_ts AS time_fired,
            e.context_id_bin,
            e.context_user_id_bin
        FROM events e
        JOIN event_types et ON e.event_type_id = et.event_type_id
        LEFT JOIN event_data ed ON e.data_id = ed.data_id
        WHERE e.time_fired_ts >= :start_ts
          AND e.time_fired_ts < :end_ts
          AND et.event_type IN :event_types
        ORDER BY e.time_fired_ts
        """
    ).bindparams(bindparam("event_types", expanding=True))


def states_query(dialect_name: str) -> TextClause:
    """States updated in [start_ts, end_ts), oldest first.

    On MariaDB/MySQL the optimizer otherwise drives the join from states_meta
    and sorts the whole result in a temp table; scanning the last_updated_ts
    index reads rows in insert order with no sort.
    """
    index_hint = (
        "FORCE INDEX (ix_states_last_updated_ts)" if dialect_name in _MYSQL_FAMILY else ""
    )
    return text(
        f"""
        SELECT
            s.state,
            s.last_updated_ts,
            s.last_changed_ts,
            s.last_reported_ts,
            s.context_id_bin,
            s.context_user_id_bin,
            s.metadata_id,
            m.entity_id,
            sa.shared_attrs AS attributes
        FROM states s {index_hint}
        JOIN states_meta m ON s.metadata_id = m.metadata_id
        LEFT JOIN state_attributes sa ON s.attributes_id = sa.attributes_id
        WHERE s.last_updated_ts >= :start_ts
          AND s.last_updated_ts < :end_ts
        ORDER BY s.last_updated_ts
        """
    )
