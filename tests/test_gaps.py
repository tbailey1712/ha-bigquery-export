"""Gap detection compares local recorder days with days present in BigQuery."""
from datetime import date, datetime, timezone

from sqlalchemy import create_engine, text

from custom_components.bigquery_export.gaps import (
    daily_state_counts,
    exported_days_from_partitions,
    find_gap_days,
)

TODAY = date(2026, 12, 25)


def d(day):
    return date(2026, 12, day)


def test_no_gaps_when_every_local_day_is_exported():
    local = {d(20): 100, d(21): 100, d(22): 100}

    assert find_gap_days(local, {d(20), d(21), d(22)}, today=TODAY) == []


def test_missing_day_inside_the_exported_range_is_reported():
    local = {d(20): 100, d(21): 250, d(22): 100}

    assert find_gap_days(local, {d(20), d(22)}, today=TODAY) == [
        {"type": "inside", "start": "2026-12-21", "end": "2026-12-21", "days": 1, "estimated_records": 250}
    ]


def test_adjacent_missing_days_merge_into_one_gap():
    local = {d(19): 10, d(20): 100, d(21): 200, d(22): 300, d(23): 10}

    gaps = find_gap_days(local, {d(19), d(23)}, today=TODAY)

    assert gaps == [
        {"type": "inside", "start": "2026-12-20", "end": "2026-12-22", "days": 3, "estimated_records": 600}
    ]


def test_gaps_before_and_after_the_exported_range_are_typed():
    local = {d(18): 5, d(19): 5, d(20): 5, d(21): 5, d(22): 5}

    gaps = find_gap_days(local, {d(20)}, today=TODAY)

    assert [(g["type"], g["start"], g["end"]) for g in gaps] == [
        ("before", "2026-12-18", "2026-12-19"),
        ("after", "2026-12-21", "2026-12-22"),
    ]


def test_nothing_exported_yet_is_one_gap():
    gaps = find_gap_days({d(20): 5, d(21): 5}, set(), today=TODAY)

    assert [(g["type"], g["days"]) for g in gaps] == [("after", 2)]


def test_day_without_local_rows_is_not_a_gap():
    local = {d(20): 100, d(21): 0, d(22): 100}

    assert find_gap_days(local, {d(20), d(22)}, today=TODAY) == []


def test_today_is_never_a_gap():
    local = {d(24): 100, TODAY: 50}

    assert find_gap_days(local, {d(24)}, today=TODAY) == []


def test_min_gap_hours_hides_short_gaps():
    local = {d(20): 100, d(21): 100, d(22): 100}

    assert find_gap_days(local, {d(20), d(22)}, today=TODAY, min_gap_hours=48) == []
    assert len(find_gap_days(local, {d(20), d(22)}, today=TODAY, min_gap_hours=24)) == 1


def test_exported_days_come_from_non_empty_day_partitions():
    partitions = [
        {"partition_id": "20261220", "total_rows": 10},
        {"partition_id": "20261221", "total_rows": 0},
        {"partition_id": "__NULL__", "total_rows": 3},
        {"partition_id": "__UNPARTITIONED__", "total_rows": 3},
    ]

    assert exported_days_from_partitions(partitions) == {d(20)}


def test_daily_state_counts_groups_rows_by_utc_day():
    engine = create_engine("sqlite://")
    day = 86400
    base = 1_800_000_000 - (1_800_000_000 % day)  # midnight UTC
    with engine.connect() as conn:
        conn.execute(text("CREATE TABLE states (state_id INTEGER PRIMARY KEY, last_updated_ts REAL)"))
        conn.execute(
            text("INSERT INTO states (last_updated_ts) VALUES (:a), (:b), (:c), (NULL)"),
            {"a": base + 10, "b": base + day - 1, "c": base + 2 * day + 5},
        )

        counts = daily_state_counts(conn)

    first = datetime.fromtimestamp(base, tz=timezone.utc).date()
    assert counts == {
        first: 2,
        first.fromordinal(first.toordinal() + 1): 0,
        first.fromordinal(first.toordinal() + 2): 1,
    }


def test_daily_state_counts_of_an_empty_table_is_empty():
    engine = create_engine("sqlite://")
    with engine.connect() as conn:
        conn.execute(text("CREATE TABLE states (state_id INTEGER PRIMARY KEY, last_updated_ts REAL)"))

        assert daily_state_counts(conn) == {}


def test_range_summary_counts_rows_entities_and_days_with_data():
    from custom_components.bigquery_export.gaps import range_summary

    engine = create_engine("sqlite://")
    day = 86400
    base = datetime(2026, 12, 20, tzinfo=timezone.utc).timestamp()
    with engine.connect() as conn:
        conn.execute(text(
            "CREATE TABLE states (state_id INTEGER PRIMARY KEY, last_updated_ts REAL, metadata_id INTEGER)"
        ))
        conn.execute(
            text("INSERT INTO states (last_updated_ts, metadata_id) VALUES"
                 " (:a, 1), (:b, 1), (:c, 2), (:outside, 3)"),
            {"a": base + 10, "b": base + 20, "c": base + 2 * day + 5, "outside": base + 5 * day},
        )

        summary = range_summary(conn, d(20), d(22))

    assert summary == {"total_records": 3, "unique_entities": 2, "days_of_data": 2}
