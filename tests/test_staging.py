"""Temp files and staging tables clean up after themselves and never leak rows into logs."""
import re
import stat
from datetime import datetime, timedelta, timezone

from custom_components.bigquery_export.staging import (
    STAGING_TTL,
    TEMP_DIR_NAME,
    clean_temp_dir,
    export_temp_dir,
    staging_expiry,
    staging_table_name,
    summarize_errors,
)


def test_temp_dir_is_private_and_inside_config(tmp_path):
    path = export_temp_dir(str(tmp_path))

    assert path == tmp_path / TEMP_DIR_NAME
    assert path.is_dir()
    assert stat.S_IMODE(path.stat().st_mode) == 0o700
    assert export_temp_dir(str(tmp_path)) == path  # idempotent


def test_clean_temp_dir_removes_leftovers_only_there(tmp_path):
    keep = tmp_path / "tmpkeep.jsonl"
    keep.write_text("x")
    temp = export_temp_dir(str(tmp_path))
    (temp / "tmpabc.jsonl").write_text("row")
    (temp / "tmpdef.jsonl").write_text("row")

    assert clean_temp_dir(str(tmp_path)) == 2
    assert list(temp.iterdir()) == []
    assert keep.exists()


def test_clean_temp_dir_without_a_dir_is_a_noop(tmp_path):
    assert clean_temp_dir(str(tmp_path)) == 0
    assert not (tmp_path / TEMP_DIR_NAME).exists()


def test_staging_table_names_are_unique_and_valid():
    names = {staging_table_name("temp_export") for _ in range(50)}

    assert len(names) == 50
    assert all(re.fullmatch(r"temp_export_\d+_[0-9a-f]{8}", name) for name in names)


def test_staging_tables_expire_after_a_day():
    now = datetime(2026, 12, 25, 12, 0, tzinfo=timezone.utc)

    assert STAGING_TTL == timedelta(hours=24)
    assert staging_expiry(now) == datetime(2026, 12, 26, 12, 0, tzinfo=timezone.utc)


def test_error_summary_never_includes_row_content():
    load_errors = [
        {"reason": "invalid", "location": "gs://x/file", "message": "Bad value 41.8781 for latitude"},
        {"reason": "invalid", "location": "gs://x/file", "message": "another secret value"},
    ]

    summary = summarize_errors(load_errors)

    assert summary == "2 error(s); first: reason=invalid location=gs://x/file"
    assert "41.8781" not in summary


def test_error_summary_handles_streaming_insert_errors():
    insert_errors = [
        {"index": 3, "errors": [{"reason": "invalid", "location": "state", "message": "secret"}]},
    ]

    assert summarize_errors(insert_errors) == "1 error(s); first: row=3 reason=invalid location=state"


def test_error_summary_of_nothing():
    assert summarize_errors(None) == "0 error(s)"
    assert summarize_errors([]) == "0 error(s)"
