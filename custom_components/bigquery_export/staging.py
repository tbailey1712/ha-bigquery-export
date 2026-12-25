"""Temporary files and BigQuery staging tables used during an export.

Both hold exported rows, so they live in a private place, are removed
when the export ends, and clean themselves up if Home Assistant stops
mid-export: leftover files are deleted at startup and staging tables
expire on their own.
"""
from __future__ import annotations

import secrets
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

TEMP_DIR_NAME = ".bigquery_export_tmp"
STAGING_TTL = timedelta(hours=24)


def export_temp_dir(config_dir: str) -> Path:
    """Return the private temp directory inside the config directory, creating it."""
    path = Path(config_dir) / TEMP_DIR_NAME
    path.mkdir(mode=0o700, exist_ok=True)
    path.chmod(0o700)
    return path


def clean_temp_dir(config_dir: str) -> int:
    """Delete files left in the temp directory by an interrupted export."""
    path = Path(config_dir) / TEMP_DIR_NAME
    if not path.is_dir():
        return 0
    removed = 0
    for leftover in path.iterdir():
        if leftover.is_file():
            leftover.unlink()
            removed += 1
    return removed


def staging_table_name(prefix: str) -> str:
    """Return a staging table name that cannot collide with a concurrent one."""
    return f"{prefix}_{int(datetime.now().timestamp())}_{secrets.token_hex(4)}"


def staging_expiry(now: datetime) -> datetime:
    """When a staging table created now deletes itself."""
    return now + STAGING_TTL


def summarize_errors(errors: list[dict[str, Any]] | None) -> str:
    """Describe BigQuery load or insert errors without their messages.

    Messages can quote row values, which must not reach the log.
    """
    if not errors:
        return "0 error(s)"
    first = errors[0]
    parts = []
    if "errors" in first:
        parts.append(f"row={first.get('index')}")
        first = (first.get("errors") or [{}])[0]
    parts.append(f"reason={first.get('reason')}")
    parts.append(f"location={first.get('location')}")
    return f"{len(errors)} error(s); first: {' '.join(parts)}"
