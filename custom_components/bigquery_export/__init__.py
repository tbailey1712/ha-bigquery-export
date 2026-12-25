"""BigQuery Export integration for Home Assistant."""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.exceptions import ConfigEntryNotReady, HomeAssistantError
from homeassistant.helpers import config_validation as cv
from homeassistant.util import dt as dt_util

from .const import (
    DOMAIN,
    SERVICE_MANUAL_EXPORT,
    SERVICE_INCREMENTAL_EXPORT,
    SERVICE_CHECK_DATABASE_RETENTION,
    SERVICE_CHECK_STATISTICS_RETENTION,
    SERVICE_ANALYZE_EXPORT_STATUS,
    SERVICE_FIND_DATA_GAPS,
    SERVICE_ESTIMATE_BACKFILL,
    SERVICE_BACKFILL_STATISTICS,
    SERVICE_RELOAD_FILTERS,
    SERVICE_REFRESH_STORAGE_STATS,
    CONF_FILTERS_FILE,
)
from .filters import FiltersFileError, repaired_options
from .coordinator import BigQueryExportCoordinator
from .services import BigQueryExportService

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR]

# Service schemas
SERVICE_MANUAL_EXPORT_SCHEMA = vol.Schema(
    {
        vol.Optional("days_back", default=30): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=365)
        ),
        vol.Optional("start_time"): cv.string,
        vol.Optional("end_time"): cv.string,
    }
)

SERVICE_FIND_DATA_GAPS_SCHEMA = vol.Schema(
    {
        vol.Optional("min_gap_hours", default=4): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=168)
        ),
    }
)

SERVICE_ESTIMATE_BACKFILL_SCHEMA = vol.Schema(
    {
        vol.Required("start_date"): cv.string,
        vol.Required("end_date"): cv.string,
    }
)

SERVICE_BACKFILL_STATISTICS_SCHEMA = vol.Schema(
    {
        vol.Optional("start_year", default=2013): vol.All(
            vol.Coerce(int), vol.Range(min=2013, max=2030)
        ),
        vol.Optional("end_year"): vol.All(
            vol.Coerce(int), vol.Range(min=2013, max=2030)
        ),
        vol.Optional("dry_run", default=False): cv.boolean,
        vol.Optional("checkpoint_year"): vol.All(
            vol.Coerce(int), vol.Range(min=2013, max=2030)
        ),
    }
)


def _get_service_and_coordinator(
    hass: HomeAssistant,
) -> tuple[BigQueryExportService | None, BigQueryExportCoordinator | None]:
    """Get the first available export service and coordinator from hass.data."""
    if DOMAIN not in hass.data:
        return None, None
    for entry_id, data in hass.data[DOMAIN].items():
        service = data.get("service")
        coordinator = data.get("coordinator")
        if service:
            return service, coordinator
    return None, None


async def _async_prepare_filters(
    hass: HomeAssistant, entry: ConfigEntry, export_service: BigQueryExportService
) -> None:
    """Repair options stored by the old single-line form, then load the filters file.

    Raises FiltersFileError if a configured filters file is unusable, so the
    entry does not start exporting with filters the user did not intend.
    """
    fixed = repaired_options(dict(entry.options))
    if fixed is not None:
        _LOGGER.warning(
            "Repaired denied attributes that an earlier options form stored as one entry; "
            "they are now %d rules",
            len(fixed["denied_attributes"]),
        )
        hass.config_entries.async_update_entry(entry, options=fixed)
    await hass.async_add_executor_job(export_service.load_filters_file)


async def _async_reload_filters(hass: HomeAssistant) -> dict[str, Any]:
    """Re-read the filters file for every entry and report the filters now in effect."""
    result: dict[str, Any] = {}
    for data in hass.data.get(DOMAIN, {}).values():
        service = data.get("service")
        if not service:
            continue
        try:
            await hass.async_add_executor_job(service.load_filters_file)
        except FiltersFileError as err:
            raise HomeAssistantError(f"Filters not reloaded, previous filters kept: {err}") from err
        filters = service.effective_filters()
        result = {
            "source": (service.entry.options.get(CONF_FILTERS_FILE) or "options"),
            "filtering_mode": filters.mode,
            "entity_patterns": len(filters.entity_patterns),
            "attribute_rules": len(filters.denied_attributes),
            "attribute_exceptions": len(filters.denied_attributes_except),
        }
    return result


async def _async_options_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Pick up a changed filters-file setting without restarting."""
    service = hass.data.get(DOMAIN, {}).get(entry.entry_id, {}).get("service")
    if not service:
        return
    try:
        await hass.async_add_executor_job(service.load_filters_file)
    except FiltersFileError as err:
        _LOGGER.error("Filters file not loaded, previous filters kept: %s", err)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up BigQuery Export from a config entry."""
    _LOGGER.debug("Setting up BigQuery Export integration")

    # Initialize the export service
    export_service = BigQueryExportService(hass, entry.data, entry)

    # Store service in hass.data BEFORE coordinator initialization
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = {
        "service": export_service,
    }

    # Initialize the coordinator
    coordinator = BigQueryExportCoordinator(hass, entry)

    try:
        await _async_prepare_filters(hass, entry, export_service)
        await export_service.async_setup()
        await coordinator.async_config_entry_first_refresh()
    except Exception as err:
        _LOGGER.error("Error setting up BigQuery Export: %s", err)
        raise ConfigEntryNotReady(f"Error setting up BigQuery Export: {err}") from err

    # Add coordinator to hass.data
    hass.data[DOMAIN][entry.entry_id]["coordinator"] = coordinator
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))

    # Forward setup to platforms
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Register services (only once for the first entry)
    if not hass.services.has_service(DOMAIN, SERVICE_MANUAL_EXPORT):
        _async_register_services(hass)

    _LOGGER.info("BigQuery Export integration setup complete")
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    _LOGGER.debug("Unloading BigQuery Export integration")

    # Unload platforms
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    if unload_ok:
        # Close BigQuery client
        entry_data = hass.data[DOMAIN].pop(entry.entry_id, {})
        service = entry_data.get("service")
        if service and service._client:
            try:
                await hass.async_add_executor_job(service._client.close)
            except Exception as err:
                _LOGGER.warning("Error closing BigQuery client: %s", err)

        # Remove services if this was the last entry
        if not hass.data[DOMAIN]:
            for svc in (
                SERVICE_MANUAL_EXPORT,
                SERVICE_INCREMENTAL_EXPORT,
                SERVICE_CHECK_DATABASE_RETENTION,
                SERVICE_CHECK_STATISTICS_RETENTION,
                SERVICE_ANALYZE_EXPORT_STATUS,
                SERVICE_FIND_DATA_GAPS,
                SERVICE_ESTIMATE_BACKFILL,
                SERVICE_BACKFILL_STATISTICS,
                SERVICE_RELOAD_FILTERS,
                SERVICE_REFRESH_STORAGE_STATS,
            ):
                hass.services.async_remove(DOMAIN, svc)

    return unload_ok


def _async_register_services(hass: HomeAssistant) -> None:
    """Register integration services."""

    async def handle_manual_export(call: ServiceCall) -> dict[str, Any] | None:
        """Handle manual export service call."""
        export_service, coordinator = _get_service_and_coordinator(hass)
        if not coordinator:
            _LOGGER.error("Could not find coordinator for manual export")
            return {"success": False, "error": "Coordinator not found"}

        days_back = call.data.get("days_back", 30)
        start_time = call.data.get("start_time")
        end_time = call.data.get("end_time")

        if start_time:
            start_time = dt_util.parse_datetime(start_time)
        if end_time:
            end_time = dt_util.parse_datetime(end_time)

        success = await coordinator.async_manual_export(
            start_time=start_time, end_time=end_time, days_back=days_back
        )

        if success:
            records = getattr(export_service, "_last_export_count", 0)
            start_str = (
                start_time.strftime("%Y-%m-%d %H:%M")
                if start_time
                else f"{days_back} days ago"
            )
            end_str = (
                end_time.strftime("%Y-%m-%d %H:%M") if end_time else "now"
            )
            await hass.services.async_call(
                "persistent_notification",
                "create",
                {
                    "message": (
                        f"**Records Exported:** {records:,}\n"
                        f"**Time Range:** {start_str} to {end_str}\n"
                        f"**Completed:** {dt_util.now().strftime('%Y-%m-%d %H:%M:%S')}"
                    ),
                    "title": "BigQuery Export Completed",
                    "notification_id": "bigquery_export_success",
                },
            )
            return {"success": True, "records_exported": records, "range": f"{start_str} to {end_str}"}
        else:
            _LOGGER.error("Manual export failed")
            return {"success": False, "error": "Export failed"}

    async def handle_incremental_export(call: ServiceCall) -> dict[str, Any] | None:
        """Handle incremental export service call."""
        export_service, coordinator = _get_service_and_coordinator(hass)
        if not export_service:
            _LOGGER.error("Could not find export service for incremental export")
            return {"success": False, "error": "Export service not found"}

        success = await export_service.async_incremental_export()
        if not success:
            reason = getattr(export_service, "last_error", None) or "see the log for details"
            raise HomeAssistantError(f"Incremental export failed: {reason}")

        if coordinator:
            await coordinator.async_refresh()

        records = getattr(export_service, "_last_export_count", 0)
        return {"success": True, "records_exported": records}

    async def handle_check_database_retention(call: ServiceCall) -> dict[str, Any] | None:
        """Handle the check_database_retention service call."""
        export_service, _ = _get_service_and_coordinator(hass)
        if not export_service:
            return {"success": False, "error": "Export service not found"}

        result = await export_service.async_check_database_retention()

        if result and result[0] is not None:
            oldest_date, newest_date, days_of_data, total_records = result

            _LOGGER.info(
                "Database retention: %s to %s (%s days, %s records)",
                oldest_date, newest_date, days_of_data, total_records,
            )

            # Update the retention sensor
            for data in hass.data[DOMAIN].values():
                sensor = data.get("sensors", {}).get("retention")
                if sensor:
                    await sensor.async_update_data(result)
                    break

            await hass.services.async_call(
                "persistent_notification",
                "create",
                {
                    "message": (
                        f"**Oldest Data:** {oldest_date}\n"
                        f"**Newest Data:** {newest_date}\n"
                        f"**Days of Data:** {days_of_data} days\n"
                        f"**Total Records:** {total_records:,}"
                    ),
                    "title": "Database Retention Check",
                    "notification_id": "bigquery_database_retention",
                },
            )
            return {"success": True, "oldest_date": str(oldest_date), "newest_date": str(newest_date), "days": days_of_data, "records": total_records}
        else:
            _LOGGER.error("Failed to check database retention")
            return {"success": False, "error": "Query returned no results"}

    async def handle_check_statistics_retention(call: ServiceCall) -> dict[str, Any] | None:
        """Handle the check_statistics_retention service call."""
        export_service, _ = _get_service_and_coordinator(hass)
        if not export_service:
            return {"success": False, "error": "Export service not found"}

        result = await export_service.async_check_statistics_retention()

        if result and result[0] is not None:
            oldest_date, newest_date, days_of_data, total_records = result

            for data in hass.data[DOMAIN].values():
                sensor = data.get("sensors", {}).get("statistics")
                if sensor:
                    await sensor.async_update_data(result)
                    break

            await hass.services.async_call(
                "persistent_notification",
                "create",
                {
                    "message": (
                        f"**Oldest Stat:** {oldest_date}\n"
                        f"**Newest Stat:** {newest_date}\n"
                        f"**Days of Stats:** {days_of_data} days\n"
                        f"**Total Records:** {total_records:,}"
                    ),
                    "title": "Statistics Table Check",
                    "notification_id": "bigquery_statistics_retention",
                },
            )
            return {"success": True, "oldest_date": str(oldest_date), "newest_date": str(newest_date), "days": days_of_data, "records": total_records}
        else:
            _LOGGER.error("Failed to check statistics retention")
            return {"success": False, "error": "Query returned no results"}

    async def handle_analyze_export_status(call: ServiceCall) -> dict[str, Any] | None:
        """Handle the analyze_export_status service call."""
        export_service, _ = _get_service_and_coordinator(hass)
        if not export_service:
            return {"success": False, "error": "Export service not found"}

        result = await export_service.async_analyze_export_status()

        if result:
            for data in hass.data[DOMAIN].values():
                sensor = data.get("sensors", {}).get("coverage")
                if sensor:
                    await sensor.async_update_data(result)
                    break

            await hass.services.async_call(
                "persistent_notification",
                "create",
                {
                    "message": (
                        f"## Local Database\n"
                        f"- **Range:** {result['local_oldest']} to {result['local_newest']}\n"
                        f"- **Days:** {result['local_days']}\n"
                        f"- **Records:** {result['local_records']:,}\n\n"
                        f"## BigQuery\n"
                        f"- **Range:** {result['bigquery_oldest']} to {result['bigquery_newest']}\n"
                        f"- **Days:** {result['bigquery_days']}\n"
                        f"- **Records:** {result['bigquery_records']:,}\n\n"
                        f"## Coverage\n"
                        f"- **Coverage:** {result['coverage_percent']}%\n"
                        f"- **Gap Before:** {result['gap_before_days']} days\n"
                        f"- **Gap After:** {result['gap_after_days']} days"
                    ),
                    "title": "Export Status Analysis",
                    "notification_id": "bigquery_export_analysis",
                },
            )
            return {"success": True, **result}
        else:
            _LOGGER.error("Failed to analyze export status")
            return {"success": False, "error": "Analysis failed"}

    async def handle_find_data_gaps(call: ServiceCall) -> dict[str, Any]:
        """Handle the find_data_gaps service call."""
        export_service, _ = _get_service_and_coordinator(hass)
        if not export_service:
            return {"success": False, "error": "Export service not found"}

        min_gap_hours = call.data.get("min_gap_hours", 4)
        gaps = await export_service.async_find_data_gaps(min_gap_hours)

        if gaps is None:
            return {"success": False, "error": "Gap analysis failed; see the log for details"}

        for data in hass.data[DOMAIN].values():
            sensor = data.get("sensors", {}).get("gaps")
            if sensor:
                await sensor.async_update_data(gaps)
                break

        if len(gaps) == 0:
            message = "No data gaps found. Local database and BigQuery are in sync."
        else:
            message = f"## Found {len(gaps)} Data Gap(s)\n\n"
            for i, gap in enumerate(gaps, 1):
                message += (
                    f"### Gap {i} ({gap['type']})\n"
                    f"- **Range:** {gap['start']} to {gap['end']}\n"
                    f"- **Days:** {gap['days']}\n"
                    f"- **Estimated Records:** {gap['estimated_records']:,}\n\n"
                )

        await hass.services.async_call(
            "persistent_notification",
            "create",
            {
                "message": message,
                "title": "Data Gap Analysis",
                "notification_id": "bigquery_data_gaps",
            },
        )
        return {"success": True, "count": len(gaps), "gaps": gaps}

    async def handle_estimate_backfill(call: ServiceCall) -> dict[str, Any]:
        """Handle the estimate_backfill service call."""
        export_service, _ = _get_service_and_coordinator(hass)
        if not export_service:
            return {"success": False, "error": "Export service not found"}

        start_date = call.data["start_date"]
        end_date = call.data["end_date"]

        result = await export_service.async_estimate_backfill(start_date, end_date)
        if not result:
            return {"success": False, "error": "Estimate failed; see the log for details"}

        await hass.services.async_call(
            "persistent_notification",
            "create",
            {
                "message": (
                    f"## Backfill Estimate\n"
                    f"**Date Range:** {result['start_date']} to {result['end_date']}\n\n"
                    f"### Data Volume\n"
                    f"- **Total Records:** {result['total_records']:,}\n"
                    f"- **Unique Entities:** {result['unique_entities']:,}\n"
                    f"- **Days of Data:** {result['days_of_data']}\n\n"
                    f"### Processing Time\n"
                    f"- **Estimated Time:** {result['estimated_hours']} hours\n"
                    f"- **Recommended Chunk Size:** {result['recommended_chunk_days']} days\n\n"
                    f"### BigQuery Costs\n"
                    f"- **Storage Size:** {result['estimated_size_gb']} GB\n"
                    f"- **Storage Cost:** ${result['estimated_storage_cost']:.4f}\n"
                    f"- **Monthly Query Cost:** ${result['estimated_query_cost_monthly']:.4f}"
                ),
                "title": "Backfill Cost Estimate",
                "notification_id": "bigquery_backfill_estimate",
            },
        )
        return {"success": True, **result}

    async def handle_backfill_statistics(call: ServiceCall) -> dict[str, Any]:
        """Handle the backfill_statistics service call."""
        export_service, _ = _get_service_and_coordinator(hass)
        if not export_service:
            return {"success": False, "error": "Export service not found"}

        start_year = call.data.get("start_year", 2013)
        end_year = call.data.get("end_year")
        dry_run = call.data.get("dry_run", False)
        checkpoint_year = call.data.get("checkpoint_year")

        _LOGGER.info(
            "Starting statistics backfill: %s-%s (dry_run=%s)",
            start_year, end_year or "current", dry_run,
        )

        result = await export_service.async_backfill_statistics(
            start_year=start_year,
            end_year=end_year,
            dry_run=dry_run,
            checkpoint_year=checkpoint_year,
        )
        if not result:
            return {"success": False, "error": "Backfill returned no result"}

        duration_min = result["duration_seconds"] / 60
        if result.get("error"):
            title = "Statistics Backfill Failed"
            message = f"**Error:** {result['error']}\n**Duration:** {duration_min:.1f} minutes"
        elif dry_run:
            title = "Statistics Backfill DRY RUN"
            message = (
                f"**Total Records:** {result['total_records']:,}\n"
                f"**Years Scanned:** {len(result['years_completed'])}\n"
                f"**Duration:** {duration_min:.1f} minutes\n\n"
                f"No data was uploaded. Run without dry_run to export."
            )
        else:
            failed = result.get("years_failed", [])
            completed = result.get("years_completed", [])
            title = (
                "Statistics Backfill Partial Success"
                if failed
                else "Statistics Backfill Complete"
            )
            message = (
                f"**Total Records:** {result['total_records']:,}\n"
                f"**Years Exported:** {len(completed)}\n"
                f"**Duration:** {duration_min:.1f} minutes"
            )
            if failed:
                message += f"\n**Failed Years:** {', '.join(map(str, failed))}"

        await hass.services.async_call(
            "persistent_notification",
            "create",
            {
                "message": message,
                "title": title,
                "notification_id": "bigquery_statistics_backfill",
            },
        )
        success = not result.get("error") and not result.get("years_failed")
        return {"success": success, **result}

    # Register all services with schemas and response support
    hass.services.async_register(
        DOMAIN, SERVICE_MANUAL_EXPORT, handle_manual_export,
        schema=SERVICE_MANUAL_EXPORT_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN, SERVICE_INCREMENTAL_EXPORT, handle_incremental_export,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN, SERVICE_CHECK_DATABASE_RETENTION, handle_check_database_retention,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN, SERVICE_CHECK_STATISTICS_RETENTION, handle_check_statistics_retention,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN, SERVICE_ANALYZE_EXPORT_STATUS, handle_analyze_export_status,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN, SERVICE_FIND_DATA_GAPS, handle_find_data_gaps,
        schema=SERVICE_FIND_DATA_GAPS_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN, SERVICE_ESTIMATE_BACKFILL, handle_estimate_backfill,
        schema=SERVICE_ESTIMATE_BACKFILL_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN, SERVICE_BACKFILL_STATISTICS, handle_backfill_statistics,
        schema=SERVICE_BACKFILL_STATISTICS_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )

    async def handle_reload_filters(call: ServiceCall) -> dict[str, Any] | None:
        """Handle the reload filters service call."""
        result = await _async_reload_filters(hass)
        return result if call.return_response else None

    hass.services.async_register(
        DOMAIN, SERVICE_RELOAD_FILTERS, handle_reload_filters,
        supports_response=SupportsResponse.OPTIONAL,
    )

    async def handle_refresh_storage_stats(call: ServiceCall) -> dict[str, Any] | None:
        """Handle the refresh storage statistics service call."""
        from .sensor import async_refresh_storage_sensors

        result: dict[str, Any] = {}
        for entry_id in list(hass.data.get(DOMAIN, {})):
            result = await async_refresh_storage_sensors(hass, entry_id)
        return result if call.return_response else None

    hass.services.async_register(
        DOMAIN, SERVICE_REFRESH_STORAGE_STATS, handle_refresh_storage_stats,
        supports_response=SupportsResponse.OPTIONAL,
    )

    _LOGGER.debug("Services registered successfully")
