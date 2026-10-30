"""The export watermark (last_export_time) must only move forward."""
import asyncio
from datetime import datetime, timedelta, timezone

from custom_components.bigquery_export.const import CONF_LAST_EXPORT_TIME
from custom_components.bigquery_export.services import BigQueryExportService

NOW = datetime(2026, 10, 30, 0, 0, tzinfo=timezone.utc)


def _service(last_export_time):
    svc = BigQueryExportService.__new__(BigQueryExportService)
    svc.config = {CONF_LAST_EXPORT_TIME: last_export_time.isoformat()} if last_export_time else {}
    svc.windows = []

    async def export_data_range(start, end, *args, **kwargs):
        svc.windows.append((start, end))
        return 1

    async def update_config_entry(ts):
        svc.config = {**svc.config, CONF_LAST_EXPORT_TIME: ts}

    svc._export_data_range = export_data_range
    svc._update_config_entry = update_config_entry
    return svc


def test_is_after_watermark():
    svc = _service(NOW)
    assert svc._is_after_watermark(NOW + timedelta(seconds=1))
    assert not svc._is_after_watermark(NOW - timedelta(days=7))
    assert _service(None)._is_after_watermark(NOW)


def test_chunked_backfill_never_moves_watermark_backwards():
    svc = _service(NOW - timedelta(hours=1))
    asyncio.run(svc._export_with_chunking(NOW - timedelta(days=21), NOW, 7, True))
    assert len(svc.windows) == 3
    assert svc.windows[0][1] == NOW  # newest-first
    assert datetime.fromisoformat(svc.config[CONF_LAST_EXPORT_TIME]) == NOW


def test_incremental_catches_up_long_gap_oldest_first_in_daily_windows(monkeypatch):
    from custom_components.bigquery_export import services

    monkeypatch.setattr(services.dt_util, "utcnow", lambda: NOW)
    svc = _service(NOW - timedelta(days=3))
    assert asyncio.run(svc.async_incremental_export())
    starts = [w[0] for w in svc.windows]
    assert starts == sorted(starts)
    assert len(svc.windows) == 4  # 3 days + 1 min overlap
    assert all(end - start <= timedelta(days=1) for start, end in svc.windows)
    assert svc.windows[-1][1] == NOW
    assert datetime.fromisoformat(svc.config[CONF_LAST_EXPORT_TIME]) == NOW


def test_incremental_keeps_progress_when_a_window_fails(monkeypatch):
    from custom_components.bigquery_export import services

    monkeypatch.setattr(services.dt_util, "utcnow", lambda: NOW)
    svc = _service(NOW - timedelta(days=3))
    ok = svc._export_data_range

    async def fail_on_third(start, end, *a, **k):
        if len(svc.windows) == 2:
            raise RuntimeError("boom")
        return await ok(start, end)

    svc._export_data_range = fail_on_third
    assert not asyncio.run(svc.async_incremental_export())
    # watermark sits at the end of the last successful window
    assert datetime.fromisoformat(svc.config[CONF_LAST_EXPORT_TIME]) == svc.windows[-1][1]
    assert svc.windows[-1][1] < NOW
