"""Only one export runs at a time."""
import asyncio

from custom_components.bigquery_export.services import BigQueryExportService

CONFIG = {"project_id": "my-project", "dataset_id": "ha_data", "service_account_key": "{}"}


def _service():
    service = BigQueryExportService(None, dict(CONFIG))
    service._client = object()
    return service


def test_second_incremental_export_is_refused_while_one_runs():
    service = _service()
    started = asyncio.Event()
    release = asyncio.Event()
    ranges = []

    async def slow_range(start, end, *args):
        ranges.append((start, end))
        started.set()
        await release.wait()
        return 5

    async def no_update(_):
        return None

    service._export_data_range = slow_range
    service._update_config_entry = no_update

    async def scenario():
        first = asyncio.create_task(service.async_incremental_export())
        await started.wait()
        second = await service.async_incremental_export()
        second_error = service.last_error
        release.set()
        return await first, second, second_error

    first, second, second_error = asyncio.run(scenario())

    assert first is True
    assert second is False
    assert second_error == "An export is already running"


def test_manual_export_is_refused_while_incremental_runs():
    service = _service()
    started = asyncio.Event()
    release = asyncio.Event()

    async def slow_range(start, end, *args):
        started.set()
        await release.wait()
        return 5

    async def no_update(_):
        return None

    service._export_data_range = slow_range
    service._update_config_entry = no_update
    statuses = []

    async def scenario():
        first = asyncio.create_task(service.async_incremental_export())
        await started.wait()
        manual = await service.async_manual_export(days_back=1, status_callback=lambda s, p=None: statuses.append((s, p)))
        release.set()
        await first
        return manual

    assert asyncio.run(scenario()) is False
    assert ("failed", "An export is already running") in statuses


def test_export_can_run_again_after_the_first_finishes():
    service = _service()

    async def quick_range(start, end, *args):
        return 1

    async def no_update(_):
        return None

    service._export_data_range = quick_range
    service._update_config_entry = no_update

    async def scenario():
        return await service.async_incremental_export(), await service.async_incremental_export()

    assert asyncio.run(scenario()) == (True, True)
