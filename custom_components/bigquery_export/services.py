"""BigQuery export services."""
from __future__ import annotations

import asyncio
import json
import logging
import tempfile
import os
import shutil
from datetime import datetime, timedelta, timezone
from typing import Any

from google.cloud import bigquery
from google.oauth2 import service_account
from sqlalchemy import text

from homeassistant.components.recorder import get_instance
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from .const import (
    BIGQUERY_SCHEMA,
    STATISTICS_LOOKBACK,
    STATISTICS_MAX_WINDOW,
    INCREMENTAL_MAX_WINDOW,
    CONF_DATASET_ID,
    CONF_FILTERING_MODE,
    CONF_FILTERS_FILE,
    CONF_LAST_EXPORT_TIME,
    CONF_PROJECT_ID,
    CONF_SERVICE_ACCOUNT_KEY,
    CONF_TABLE_ID,
    DEFAULT_BATCH_SIZE,
    DEFAULT_MAX_BYTES_BILLED,
    DEFAULT_TABLE_ID,
    DOMAIN,
    FILTERING_MODE_INCLUDE,
    CONF_EXPORT_EVENTS,
    CONF_EVENT_TYPES,
    DEFAULT_EXPORT_EVENTS,
    DEFAULT_EVENT_TYPES,
    EVENT_TYPE_AUTOMATION,
    EVENT_TYPE_SCRIPT_STARTED,
    EVENT_TYPE_SCENE_ACTIVATED,
    EVENT_TYPE_STATE_CHANGED,
    EVENT_TYPE_CALL_SERVICE,
)
from .bigquery_ops import (
    build_merge_query,
    build_statistics_merge_query,
    partition_dates_for,
)
from .features import (
    safe_float,
    extract_room_from_entity,
    categorize_device,
    extract_domain_features,
    compute_time_features,
    encode_cyclic_time,
    infer_occupancy,
    get_entity_metadata,
    prefetch_registries,
)
from .storage_stats import collect_storage_stats
from .filters import (
    FilterConfig,
    filters_from_options,
    load_filters_file,
    resolve_filters_path,
)
from .utils import (
    _resolve_secret,
    validate_bigquery_identifiers,
    validate_service_account_key,
    should_export_entity,
    sanitize_attributes,
    log_security_event,
)

_LOGGER = logging.getLogger(__name__)


def _floor_hour(ts: datetime) -> datetime:
    """Truncate a datetime to the start of its hour."""
    return ts.replace(minute=0, second=0, microsecond=0)


def statistics_window(start_time: datetime, end_time: datetime) -> tuple[datetime, datetime]:
    """Return the statistics start_ts window to export alongside a states window.

    HA writes the hourly row for hour H (start_ts = H) at about H+1:00, so the
    states window [last run, now) never contains a freshly written row's
    start_ts. Export complete hours up to floor_hour(end_time) instead, reaching
    back at least STATISTICS_LOOKBACK. Both ends are hour-aligned, so
    consecutive windows (incremental runs, backfill chunks) leave no gaps;
    overlaps are harmless because statistics are MERGEd.
    """
    stats_end = _floor_hour(end_time)
    stats_start = _floor_hour(min(start_time, stats_end - STATISTICS_LOOKBACK))
    return stats_start, stats_end


def _build_statistics_row(row, export_timestamp: str, export_batch_id: str) -> dict[str, Any]:
    """Build a statistics_data row from a recorder statistics row.

    Recorder *_ts columns are UTC epoch seconds and are written as UTC.
    Only the hourly statistics table is read, hence the fixed period.
    """
    entity_id = row.statistic_id if row.statistic_id and "." in row.statistic_id else None
    domain = entity_id.split(".", 1)[0] if entity_id else None

    def _utc_iso(ts):
        return datetime.fromtimestamp(ts, tz=dt_util.UTC).isoformat() if ts is not None else None

    def _float(value):
        return float(value) if value is not None else None

    return {
        "record_id": f"{row.statistic_id}_{int(row.start_ts)}",
        "statistic_id": row.statistic_id,
        "entity_id": entity_id,
        "start_ts": _utc_iso(row.start_ts),
        "created_ts": _utc_iso(row.created_ts),
        "last_reset_ts": _utc_iso(row.last_reset_ts),
        "mean": _float(row.mean),
        "min": _float(row.min),
        "max": _float(row.max),
        "sum": _float(row.sum),
        "state": _float(row.state),
        "source": row.source,
        "unit_of_measurement": row.unit_of_measurement,
        "has_mean": bool(row.has_mean),
        "has_sum": bool(row.has_sum),
        "domain": domain,
        "friendly_name": row.friendly_name,
        "is_hourly": True,
        "is_daily": False,
        "period_seconds": 3600,
        "export_timestamp": export_timestamp,
        "export_batch_id": export_batch_id,
    }


def _entity_export_filter(filtering_mode: str, patterns: list[str]):
    """Return a memoized entity_id -> export? decision.

    Matching every row against every glob pattern dominated per-row CPU in
    bulk exports; a recorder DB has a few thousand entities, so decide once each.
    In include mode patterns are an allowlist; otherwise they are exclusions.
    """
    decisions: dict[str, bool] = {}

    def should_export(entity_id: str) -> bool:
        decision = decisions.get(entity_id)
        if decision is None:
            matched = should_export_entity(entity_id, patterns)
            decision = matched if filtering_mode == FILTERING_MODE_INCLUDE else not matched
            decisions[entity_id] = decision
        return decision

    return should_export


def _build_state_record(
    row,
    attributes: dict,
    last_changed_iso: str | None,
    last_updated_iso: str | None,
    domain: str | None,
    friendly_name: str,
    unit_of_measurement: str | None,
    entity_metadata: dict[str, Any],
    time_features: dict[str, Any],
    domain_features: dict[str, Any],
    cyclic_time: dict[str, float],
    occupancy_score: float | None,
    occupancy_confidence: str | None,
    export_timestamp: str,
) -> dict[str, Any]:
    """Build a unified timeline record for a state row.

    Returns a dict matching the MERGE_COLUMNS schema, with record_id,
    record_type, and timestamp populated for state records.
    """
    lc_ts = last_changed_iso or last_updated_iso
    # Identity is last_updated: attribute-only updates share last_changed.
    record_id = f"state_{row.entity_id}_{(row.last_updated_ts or 0):.6f}"

    record = {
        "record_id": record_id,
        "timestamp": lc_ts,
        "record_type": "state",
        "entity_id": row.entity_id,
        "state": row.state,
        "attributes": json.dumps(attributes) if attributes else None,
        "last_changed": last_changed_iso,
        "last_updated": last_updated_iso,
        "context_id": row.context_id,
        "context_user_id": row.context_user_id,
        "domain": domain,
        "friendly_name": friendly_name,
        "unit_of_measurement": unit_of_measurement,
        "area_id": entity_metadata["area_id"],
        "area_name": entity_metadata["area_name"],
        "event_type": None,
        "event_data": None,
        "triggered_by": None,
        "hour_of_day": time_features.get("hour_of_day"),
        "day_of_week": time_features.get("day_of_week"),
        "is_weekend": time_features.get("is_weekend"),
        "is_night": time_features.get("is_night"),
        "time_of_day": time_features.get("time_of_day"),
        "month": time_features.get("month"),
        "season": time_features.get("season"),
        "state_changed": time_features.get("state_changed"),
        "state_numeric": domain_features.get("state_numeric"),
        "temperature_value": domain_features.get("temperature_value"),
        "humidity_value": domain_features.get("humidity_value"),
        "power_value": domain_features.get("power_value"),
        "energy_value": domain_features.get("energy_value"),
        "room": domain_features.get("room"),
        "device_category": domain_features.get("device_category"),
        "hvac_mode": domain_features.get("hvac_mode"),
        "hvac_action": domain_features.get("hvac_action"),
        "target_temperature": domain_features.get("target_temperature"),
        "current_temperature": domain_features.get("current_temperature"),
        "fan_mode": domain_features.get("fan_mode"),
        "hour_sin": cyclic_time.get("hour_sin"),
        "hour_cos": cyclic_time.get("hour_cos"),
        "day_sin": cyclic_time.get("day_sin"),
        "day_cos": cyclic_time.get("day_cos"),
        "state_delta": None,
        "state_derivative": None,
        "time_since_last_change": None,
        "occupancy_score": occupancy_score,
        "occupancy_confidence": occupancy_confidence,
        "export_timestamp": export_timestamp,
    }

    if entity_metadata["labels"]:
        record["labels"] = entity_metadata["labels"]

    return record


def parse_event_data(event_type: str, event_data_json: str) -> tuple[str | None, str | None, dict[str, Any]]:
    """Parse event data JSON to extract entity_id, triggered_by, and clean event data.

    Args:
        event_type: Type of event (automation_triggered, script_started, etc.)
        event_data_json: JSON string of event data

    Returns:
        Tuple of (entity_id, triggered_by, parsed_event_data_dict)
    """
    try:
        if not event_data_json:
            return None, None, {}

        event_data = json.loads(event_data_json)

        # Extract entity_id based on event type
        entity_id = None
        triggered_by = None

        if event_type == EVENT_TYPE_AUTOMATION:
            # automation_triggered: {"name": "...", "entity_id": "automation.xxx", "source": "..."}
            entity_id = event_data.get("entity_id")
            triggered_by = event_data.get("source")

        elif event_type == EVENT_TYPE_SCRIPT_STARTED:
            # script_started: {"name": "...", "entity_id": "script.xxx"}
            entity_id = event_data.get("entity_id")

        elif event_type == EVENT_TYPE_SCENE_ACTIVATED:
            # scene_activated: {"name": "...", "entity_id": "scene.xxx"}
            entity_id = event_data.get("entity_id")

        elif event_type == EVENT_TYPE_CALL_SERVICE:
            # call_service: {"domain": "...", "service": "...", "service_data": {...}}
            # For services, we'll use domain.service as the "entity"
            domain = event_data.get("domain")
            service = event_data.get("service")
            if domain and service:
                entity_id = f"{domain}.{service}"

        elif event_type == EVENT_TYPE_STATE_CHANGED:
            # state_changed: {"entity_id": "...", "old_state": {...}, "new_state": {...}}
            entity_id = event_data.get("entity_id")

        return entity_id, triggered_by, event_data

    except json.JSONDecodeError as err:
        _LOGGER.warning("Failed to parse event data JSON: %s", err)
        return None, None, {}
    except Exception as err:
        _LOGGER.debug("Error parsing event data: %s", err)
        return None, None, {}


def convert_event_to_timeline_record(
    event_row,
    hass: HomeAssistant,
    export_timestamp: str
) -> dict[str, Any] | None:
    """Convert a recorder event row to a unified timeline record.

    Args:
        event_row: Row from events table
        hass: Home Assistant instance for metadata lookup
        export_timestamp: Timestamp of this export operation

    Returns:
        Dictionary in timeline record format, or None if event should be skipped
    """
    try:
        # Parse event data to extract entity_id
        entity_id, triggered_by, event_data = parse_event_data(
            event_row.event_type,
            event_row.event_data
        )

        # Skip events without entity_id (can't associate them)
        if not entity_id:
            return None

        # Convert time_fired timestamp to datetime
        time_fired = datetime.fromtimestamp(event_row.time_fired, tz=dt_util.UTC)

        # Extract domain from entity_id
        domain = entity_id.split(".")[0] if "." in entity_id else None

        # Get entity metadata (labels, areas)
        entity_metadata = get_entity_metadata(hass, entity_id)

        # Compute time-based features
        time_features = compute_time_features(time_fired)

        # Generate a unique record_id
        # Format: event_<event_id>_<timestamp>
        record_id = f"event_{event_row.event_id}_{int(time_fired.timestamp())}"

        # Create timeline record
        record = {
            # Core identity (unified timeline model)
            "record_id": record_id,
            "timestamp": time_fired.isoformat(),
            "record_type": "event",

            # Entity info
            "entity_id": entity_id,
            "domain": domain,

            # State-specific fields (NULL for events, but use timestamp for required fields)
            "state": None,
            "attributes": None,  # Use attributes instead of state_attributes for consistency
            "last_updated": time_fired.isoformat(),  # Use event time for required field
            "last_changed": time_fired.isoformat(),  # Use event time for required field

            # Event-specific fields
            "event_type": event_row.event_type,
            "event_data": json.dumps(event_data) if event_data else None,
            "triggered_by": triggered_by,

            # Context linking
            "context_id": event_row.context_id,
            "context_user_id": event_row.context_user_id,

            # Metadata from entity registry
            "friendly_name": event_data.get("name") if event_data else None,
            "unit_of_measurement": None,
            "area_id": entity_metadata.get("area_id"),
            "area_name": entity_metadata.get("area_name"),

            # Export metadata
            "export_timestamp": export_timestamp,
        }

        # Add labels if present
        if entity_metadata.get("labels"):
            record["labels"] = entity_metadata["labels"]

        # Add time features
        record.update(time_features)

        return record

    except Exception as err:
        _LOGGER.warning("Failed to convert event to timeline record: %s", err)
        return None


class BigQueryExportService:
    """Service for exporting data to BigQuery."""

    def __init__(self, hass: HomeAssistant, config: dict[str, Any], entry=None) -> None:
        """Initialize the export service."""
        self.hass = hass
        self.config = config
        self.entry = entry
        self._client: bigquery.Client | None = None
        self._table_ref: bigquery.TableReference | None = None
        self._last_export_count: int = 0
        self._table_verified: bool = False
        self._file_filters: FilterConfig | None = None

    async def async_collect_storage_stats(self) -> dict[str, Any]:
        """Collect history, growth, attribute and cost statistics from BigQuery."""
        return await self.hass.async_add_executor_job(
            collect_storage_stats,
            self._client,
            self.config[CONF_PROJECT_ID],
            self.config[CONF_DATASET_ID],
            self.config.get(CONF_TABLE_ID, DEFAULT_TABLE_ID),
            datetime.now(timezone.utc),
        )

    def _should_export_events(self) -> bool:
        """Check if events export is enabled in configuration."""
        # Check options first, then data, default to True
        if self.entry:
            return self.entry.options.get(
                CONF_EXPORT_EVENTS,
                self.entry.data.get(CONF_EXPORT_EVENTS, DEFAULT_EXPORT_EVENTS)
            )
        return self.config.get(CONF_EXPORT_EVENTS, DEFAULT_EXPORT_EVENTS)

    def _get_event_types(self) -> list[str]:
        """Get configured event types to export."""
        # Check options first, then data, default to DEFAULT_EVENT_TYPES
        if self.entry:
            return self.entry.options.get(
                CONF_EVENT_TYPES,
                self.entry.data.get(CONF_EVENT_TYPES, DEFAULT_EVENT_TYPES)
            )
        return self.config.get(CONF_EVENT_TYPES, DEFAULT_EVENT_TYPES)

    @property
    def _fq_table(self) -> str:
        """Return validated fully-qualified BigQuery table name for use in SQL."""
        p = self._table_ref.project
        d = self._table_ref.dataset_id
        t = self._table_ref.table_id
        validate_bigquery_identifiers(p, d, t)
        return f"`{p}.{d}.{t}`"

    def _options(self) -> dict[str, Any]:
        return self.entry.options if self.entry else self.config

    def effective_filters(self) -> FilterConfig:
        """Filters for the next export: the filters file if configured, else the options."""
        if self._file_filters is not None:
            return self._file_filters
        return filters_from_options(self._options())

    def load_filters_file(self) -> FilterConfig | None:
        """(Re)read the configured filters file. Blocking; call from an executor.

        Raises FiltersFileError and keeps the previous filters if the file is unusable.
        """
        name = (self._options().get(CONF_FILTERS_FILE) or "").strip()
        if not name:
            self._file_filters = None
            return None
        path = resolve_filters_path(self.hass.config.config_dir, name)
        self._file_filters = load_filters_file(path)
        _LOGGER.info(
            "Filters loaded from %s: mode=%s, %d entity patterns, %d attribute rules, %d exceptions",
            path,
            self._file_filters.mode,
            len(self._file_filters.entity_patterns),
            len(self._file_filters.denied_attributes),
            len(self._file_filters.denied_attributes_except),
        )
        return self._file_filters

    async def async_setup(self) -> None:
        """Set up the BigQuery client."""
        try:
            # Resolve secret reference if needed
            service_account_key = _resolve_secret(self.hass, self.config[CONF_SERVICE_ACCOUNT_KEY])

            # Validate service account key
            service_account_info = validate_service_account_key(service_account_key)

            # Validate BigQuery identifiers
            validate_bigquery_identifiers(
                self.config[CONF_PROJECT_ID],
                self.config[CONF_DATASET_ID],
                self.config.get(CONF_TABLE_ID, DEFAULT_TABLE_ID)
            )

            # Create credentials and client in executor (blocking I/O)
            def _create_client():
                credentials = service_account.Credentials.from_service_account_info(
                    service_account_info
                )
                return bigquery.Client(
                    credentials=credentials,
                    project=self.config[CONF_PROJECT_ID]
                )

            self._client = await self.hass.async_add_executor_job(_create_client)

            # Set up table reference
            dataset_id = self.config[CONF_DATASET_ID]
            table_id = self.config.get(CONF_TABLE_ID, DEFAULT_TABLE_ID)
            self._table_ref = self._client.dataset(dataset_id).table(table_id)

            # Ensure table exists
            await self._ensure_table_exists()

            log_security_event(
                self.hass,
                "bigquery_connection_success",
                {"project_id": self.config[CONF_PROJECT_ID]},
                "info"
            )

            _LOGGER.info("BigQuery export service initialized successfully")

        except ValueError as err:
            _LOGGER.error("Invalid configuration: %s", err)
            log_security_event(
                self.hass,
                "bigquery_connection_failed",
                {"error": "invalid_configuration", "project_id": self.config.get(CONF_PROJECT_ID)},
                "error"
            )
            raise
        except Exception as err:
            _LOGGER.error("Error setting up BigQuery export service", exc_info=True)
            log_security_event(
                self.hass,
                "bigquery_connection_failed",
                {"error": "connection_failed", "project_id": self.config.get(CONF_PROJECT_ID)},
                "error"
            )
            raise

    async def _ensure_table_exists(self) -> None:
        """Ensure the BigQuery table exists with proper schema.

        Uses a cached flag to avoid checking on every export.
        """
        if self._table_verified:
            return

        def _create_or_update_table():
            from google.api_core import exceptions as gcp_exceptions

            try:
                # Check if table exists
                table = self._client.get_table(self._table_ref)
                _LOGGER.info("Table exists: %s", table.table_id)

                # Check if we need to add new columns (for schema migration)
                existing_fields = {field.name for field in table.schema}
                new_fields_needed = []

                for field_def in BIGQUERY_SCHEMA:
                    if field_def["name"] not in existing_fields:
                        new_fields_needed.append(
                            bigquery.SchemaField(field_def["name"], field_def["type"], field_def["mode"])
                        )

                # Add missing columns
                if new_fields_needed:
                    _LOGGER.info("Adding %d new columns to table: %s", len(new_fields_needed), [f.name for f in new_fields_needed])
                    new_schema = list(table.schema) + new_fields_needed
                    table.schema = new_schema
                    table = self._client.update_table(table, ["schema"])
                    _LOGGER.info("Table schema updated successfully")

                return table

            except gcp_exceptions.NotFound:
                # Table doesn't exist, create it
                _LOGGER.info("Creating table: %s", self._table_ref.table_id)

                # Create table schema
                schema = [
                    bigquery.SchemaField(field["name"], field["type"], field["mode"])
                    for field in BIGQUERY_SCHEMA
                ]

                # Create table
                table = bigquery.Table(self._table_ref, schema=schema)

                # Set up partitioning and clustering for unified timeline.
                # Partition by last_changed — it's the meaningful time dimension for
                # state records and is what the MERGE ON clause matches against.
                # (timestamp is only set for event records, not states.)
                table.time_partitioning = bigquery.TimePartitioning(
                    type_=bigquery.TimePartitioningType.DAY,
                    field="last_changed"
                )
                table.clustering_fields = ["record_type", "domain", "entity_id"]  # Optimize for record_type queries

                # Create the table
                created_table = self._client.create_table(table)
                _LOGGER.info("Table created successfully: %s", created_table.table_id)
                return created_table

        # Run in executor to avoid blocking
        await self.hass.async_add_executor_job(_create_or_update_table)
        self._table_verified = True

    async def async_manual_export(
        self, 
        start_time: datetime | None = None, 
        end_time: datetime | None = None,
        days_back: int = 30,
        use_bulk_upload: bool = True,
        status_callback = None,
        chunk_size_days: int = 7,
        use_smart_chunking: bool = False
    ) -> bool:
        """Perform a manual export of data with automatic chunking.
        
        Args:
            start_time: Start time for export (optional)
            end_time: End time for export (optional, defaults to now)
            days_back: Number of days back to export if no times specified
            use_bulk_upload: If True, use bulk file upload for large datasets (>10K records)
            chunk_size_days: Maximum days per chunk (default: 7)
            use_smart_chunking: If True, avoid reprocessing already exported data (for incremental syncs)
        """
        _LOGGER.info("Manual export requested: %s to %s (%d days)", start_time, end_time, days_back)
        
        if status_callback:
            status_callback("connecting", "Validating BigQuery connection...")
        
        if not self._client:
            _LOGGER.error("BigQuery client not initialized")
            if status_callback:
                status_callback("failed", "BigQuery client not initialized")
            return False
        
        try:
            # Set default time range if not provided
            if end_time is None:
                end_time = dt_util.utcnow()
            
            if start_time is None:
                start_time = end_time - timedelta(days=days_back)
            
            _LOGGER.info("Export range: %s to %s", start_time, end_time)
            
            # Calculate total time range
            total_duration = end_time - start_time
            total_days = total_duration.days + (total_duration.seconds / 86400)
            
            # Determine if we need chunking
            if total_days > chunk_size_days:
                chunk_type = "smart" if use_smart_chunking else "regular"
                _LOGGER.info("Using %s chunking for %.1f days", chunk_type, total_days)
                
                if status_callback:
                    status_callback("planning", f"Planning {chunk_type} export: {total_days:.1f} days...")
                
                return await self._export_with_chunking(start_time, end_time, chunk_size_days, use_bulk_upload, status_callback, use_smart_chunking)
            else:
                _LOGGER.info("Using single export for %.1f days", total_days)
                
                if status_callback:
                    status_callback("analyzing", "Analyzing data range...")
                
                records_exported = await self._export_data_range(start_time, end_time, use_bulk_upload, status_callback)
                
                if status_callback:
                    status_callback("completed", f"Successfully exported {records_exported} records")
                
                self._last_export_count = records_exported
                _LOGGER.info("Manual export completed: %s records", records_exported)
                return True
            
        except Exception as err:
            _LOGGER.error("Error during manual export: %s", err, exc_info=True)
            if status_callback:
                status_callback("failed", f"Export failed: {str(err)}")
            return False

    async def _export_with_chunking(
        self,
        start_time: datetime,
        end_time: datetime,
        chunk_size_days: int,
        use_bulk_upload: bool,
        status_callback = None,
        use_smart_chunking: bool = False
    ) -> bool:
        """Export large time ranges by breaking them into smaller chunks."""
        chunk_type = "smart" if use_smart_chunking else "regular"
        _LOGGER.info("Starting %s chunked export from %s to %s", chunk_type, start_time, end_time)
        
        # Only use smart logic for incremental syncs, not manual historical exports
        if use_smart_chunking:
            # Get last successful export time to avoid reprocessing
            last_export_time = await self._get_last_export_time()
            
            # Adjust start time to avoid reprocessing already exported data
            if last_export_time and last_export_time >= start_time:
                start_time = last_export_time
                _LOGGER.info("Smart chunking: adjusting start time to %s (last export time)", start_time)
            
            # Check if there's actually any new data to export
            if start_time >= end_time:
                _LOGGER.info("No new data to export (last export: %s, end: %s)", start_time, end_time)
                if status_callback:
                    status_callback("completed", "No new data to export")
                self._last_export_count = 0
                return True
        
        total_records_exported = 0
        chunk_count = 0
        
        # Calculate total chunks for progress reporting
        total_duration = end_time - start_time
        total_days = total_duration.days + (total_duration.seconds / 86400)
        total_chunks = int((total_days + chunk_size_days - 1) // chunk_size_days)  # Round up
        
        _LOGGER.info("%s chunking: %d chunks of %d days each (%.1f days total)", 
                    chunk_type, total_chunks, chunk_size_days, total_days)
        
        # Process chunks from most recent to oldest
        current_end = end_time
        
        try:
            while current_end > start_time:
                chunk_count += 1
                current_start = max(start_time, current_end - timedelta(days=chunk_size_days))
                
                if status_callback:
                    chunk_duration = current_end - current_start
                    chunk_days = chunk_duration.days + (chunk_duration.seconds / 86400)
                    status_callback("chunking", 
                                  f"Processing chunk {chunk_count}/{total_chunks} ({chunk_days:.1f} days)...")
                
                # Export this chunk
                chunk_records = await self._export_data_range(
                    current_start, current_end, use_bulk_upload, 
                    lambda status, progress: status_callback("chunking", 
                        f"Chunk {chunk_count}/{total_chunks}: {progress}") if status_callback else None
                )
                
                total_records_exported += chunk_records
                _LOGGER.info("Chunk %d/%d completed: %s records", chunk_count, total_chunks, chunk_records)
                
                # Chunks run newest-first, so only the first chunk can advance the
                # watermark; older chunks must not move it backwards.
                if self._is_after_watermark(current_end):
                    await self._update_config_entry(current_end.isoformat())
                
                # Move to next chunk (going backwards in time)
                current_end = current_start
                
                # Small delay between chunks to avoid overwhelming the database
                if chunk_count < total_chunks:
                    await asyncio.sleep(1)
            
            # Store the total export count
            self._last_export_count = total_records_exported
            
            if status_callback:
                status_callback("completed", 
                              f"{chunk_type.title()} export completed: {total_records_exported:,} records in {chunk_count} chunks")
            
            _LOGGER.info("%s chunked export completed: %s total records in %d chunks", 
                        chunk_type.title(), total_records_exported, chunk_count)
            return True
            
        except Exception as err:
            _LOGGER.error("Error during chunked export at chunk %d/%d: %s", chunk_count, total_chunks, err)
            if status_callback:
                status_callback("failed", f"Chunked export failed at chunk {chunk_count}/{total_chunks}: {str(err)}")
            return False

    async def _get_last_export_time(self) -> datetime | None:
        """Get the timestamp of the last successful export."""
        try:
            # Query BigQuery to get the latest export_timestamp
            query = f"""
                SELECT MAX(export_timestamp) as last_export
                FROM {self._fq_table}
            """
            
            def _query():
                job_config = bigquery.QueryJobConfig(maximum_bytes_billed=DEFAULT_MAX_BYTES_BILLED)
                query_job = self._client.query(query, job_config=job_config)
                results = query_job.result()
                for row in results:
                    return row.last_export
                return None
            
            last_export = await self.hass.async_add_executor_job(_query)
            
            if last_export:
                _LOGGER.info("Last export time found: %s", last_export)
                return last_export
            else:
                _LOGGER.info("No previous exports found")
                return None
                
        except Exception as err:
            _LOGGER.warning("Could not determine last export time: %s", err)
            return None

    async def async_incremental_export(self) -> bool:
        """Perform an incremental export based on last export time."""
        _LOGGER.info("Starting incremental export")

        try:
            # Get last export time from persistent storage
            last_export_time = self.config.get(CONF_LAST_EXPORT_TIME)

            if last_export_time:
                try:
                    start_time = datetime.fromisoformat(last_export_time)
                except ValueError:
                    _LOGGER.warning("Invalid last export time format, starting from 7 days ago")
                    start_time = dt_util.utcnow() - timedelta(days=7)
            else:
                # First export, get data from the last 7 days
                start_time = dt_util.utcnow() - timedelta(days=7)
                _LOGGER.info("First incremental export, starting from 7 days ago")

            end_time = dt_util.utcnow()

            # Ensure we don't have gaps - subtract 1 minute from start time for overlap
            start_time = start_time - timedelta(minutes=1)

            _LOGGER.info("Incremental export range: %s to %s", start_time, end_time)

            # Export oldest-first in windows of at most INCREMENTAL_MAX_WINDOW,
            # advancing the watermark after each, so a long gap (HA downtime,
            # disabled automation) neither loads weeks of states at once nor
            # leaves a hole behind the watermark if a later window fails.
            records_exported = 0
            window_start = start_time
            while window_start < end_time:
                window_end = min(window_start + INCREMENTAL_MAX_WINDOW, end_time)
                records_exported += await self._export_data_range(window_start, window_end)
                await self._update_config_entry(window_end.isoformat())
                window_start = window_end

            _LOGGER.info("Incremental export completed: %d records exported", records_exported)
            return True

        except Exception as err:
            _LOGGER.error("Error during incremental export: %s", err)
            return False

    def _is_after_watermark(self, ts: datetime) -> bool:
        """Return True if ts is later than the stored last export time."""
        last_export_time = self.config.get(CONF_LAST_EXPORT_TIME)
        if not last_export_time:
            return True
        try:
            return ts > datetime.fromisoformat(last_export_time)
        except (ValueError, TypeError):
            return True

    async def _update_config_entry(self, last_export_time: str) -> None:
        """Update the config entry with new last export time.

        Args:
            last_export_time: ISO format timestamp of last export
        """
        if not self.entry:
            _LOGGER.warning("No config entry available to update last export time")
            return

        # Create a mutable copy of the config data
        new_data = dict(self.entry.data)
        new_data[CONF_LAST_EXPORT_TIME] = last_export_time

        # Update the config entry
        self.hass.config_entries.async_update_entry(
            self.entry,
            data=new_data
        )

        # Update our local reference to the config
        self.config = new_data

        _LOGGER.debug("Updated last export time to: %s", last_export_time)

    async def _update_statistics_export_sensor(
        self, status: str, records: int, error: str | None
    ) -> None:
        """Update the statistics export sensor with latest export metrics.

        Args:
            status: Export status ('success' or 'failed')
            records: Number of records exported
            error: Error message if failed, None if successful
        """
        try:
            # Get the sensor from hass.data
            entry_id = self.entry.entry_id if self.entry else None
            if not entry_id or DOMAIN not in self.hass.data:
                return

            sensors = self.hass.data[DOMAIN].get(entry_id, {}).get("sensors", {})
            statistics_export_sensor = sensors.get("statistics_export")

            if not statistics_export_sensor:
                _LOGGER.debug("Statistics export sensor not found, skipping update")
                return

            # Get existing data to track total exports
            current_data = statistics_export_sensor._export_data or {}
            total_exports = current_data.get("total_exports", 0)

            # Update sensor data
            sensor_data = {
                "status": status,
                "last_export_time": dt_util.utcnow().isoformat(),
                "last_export_records": records,
                "total_exports": total_exports + 1,
                "last_error": error,
            }

            await statistics_export_sensor.async_update_data(sensor_data)
            _LOGGER.debug("Updated statistics export sensor: %s (%d records)", status, records)

        except Exception as err:
            _LOGGER.warning("Failed to update statistics export sensor: %s", err)

    async def _query_events(
        self,
        start_time: datetime,
        end_time: datetime,
        event_types: list[str] | None = None
    ) -> list:
        """Query events table from recorder database.

        Args:
            start_time: Start of time range
            end_time: End of time range
            event_types: List of event types to query (defaults to DEFAULT_EVENT_TYPES)

        Returns:
            List of event rows with event_id, event_type, event_data, time_fired, context_id, context_user_id
        """
        if event_types is None:
            event_types = DEFAULT_EVENT_TYPES

        if not event_types:
            _LOGGER.debug("No event types configured, skipping events query")
            return []

        def _query():
            recorder = get_instance(self.hass)
            if not recorder:
                _LOGGER.warning("Recorder not available for events query")
                return []

            with recorder.get_session() as session:
                try:
                    # Convert datetime to Unix timestamps
                    start_ts = start_time.timestamp()
                    end_ts = end_time.timestamp()

                    # Build query for events table (modern HA schema with normalized tables)
                    # Events table schema: event_id, event_type_id, data_id, time_fired_ts, context_id_bin, etc.
                    query = text("""
                        SELECT
                            e.event_id,
                            et.event_type,
                            ed.shared_data as event_data,
                            e.time_fired_ts as time_fired,
                            LOWER(HEX(e.context_id_bin)) as context_id,
                            LOWER(HEX(e.context_user_id_bin)) as context_user_id
                        FROM events e
                        JOIN event_types et ON e.event_type_id = et.event_type_id
                        LEFT JOIN event_data ed ON e.data_id = ed.data_id
                        WHERE e.time_fired_ts >= :start_ts
                          AND e.time_fired_ts < :end_ts
                          AND et.event_type IN :event_types
                        ORDER BY e.time_fired_ts
                    """)

                    # Debug: Log the query parameters
                    _LOGGER.info("Events query parameters: start_ts=%s, end_ts=%s, event_types=%s",
                               start_ts, end_ts, event_types)

                    # First check if any events exist in this time range
                    count_query = text("""
                        SELECT COUNT(*) as total, COUNT(DISTINCT et.event_type) as unique_types
                        FROM events e
                        JOIN event_types et ON e.event_type_id = et.event_type_id
                        WHERE e.time_fired_ts >= :start_ts AND e.time_fired_ts < :end_ts
                    """)
                    count_result = session.execute(count_query, {"start_ts": start_ts, "end_ts": end_ts})
                    count_row = count_result.fetchone()
                    _LOGGER.info("Events in time range: total=%s, unique_types=%s",
                               count_row.total if count_row else 0,
                               count_row.unique_types if count_row else 0)

                    # Check what event types exist
                    types_query = text("""
                        SELECT et.event_type, COUNT(*) as count
                        FROM events e
                        JOIN event_types et ON e.event_type_id = et.event_type_id
                        WHERE e.time_fired_ts >= :start_ts AND e.time_fired_ts < :end_ts
                        GROUP BY et.event_type
                        ORDER BY count DESC
                        LIMIT 10
                    """)
                    types_result = session.execute(types_query, {"start_ts": start_ts, "end_ts": end_ts})
                    types_rows = types_result.fetchall()
                    _LOGGER.info("Top event types in range: %s",
                               [(row.event_type, row.count) for row in types_rows])

                    # Execute main query
                    result = session.execute(
                        query,
                        {
                            "start_ts": start_ts,
                            "end_ts": end_ts,
                            "event_types": tuple(event_types)
                        }
                    )

                    rows = result.fetchall()
                    _LOGGER.info("Queried %d events matching types %s from %s to %s",
                               len(rows), event_types, start_time, end_time)
                    return rows

                except Exception as err:
                    _LOGGER.error("Error querying events: %s", err, exc_info=True)
                    return []

        return await self.hass.async_add_executor_job(_query)

    async def _export_data_range(
        self, start_time: datetime, end_time: datetime, use_bulk_upload: bool = True, status_callback = None
    ) -> int:
        """Export data for a specific time range.

        This method exports both state changes and events (if enabled) to create a unified timeline.
        """
        _LOGGER.info("Exporting data range: %s to %s", start_time, end_time)

        # Check if events export is enabled
        export_events = self._should_export_events()
        event_types = self._get_event_types() if export_events else []

        if export_events:
            _LOGGER.info("Events export enabled for types: %s", event_types)
        else:
            _LOGGER.info("Events export disabled")

        # Get recorder instance
        recorder = get_instance(self.hass)
        if not recorder:
            _LOGGER.error("Recorder not available")
            raise RuntimeError("Recorder not available")

        # Set export timestamp once for consistency
        export_timestamp = dt_util.utcnow().isoformat()

        # Query events if enabled (do this first, before the executor)
        event_records = []
        if export_events and event_types:
            if status_callback:
                status_callback("querying", "Querying events...")
            event_rows = await self._query_events(start_time, end_time, event_types)

            # Convert events to timeline records
            for event_row in event_rows:
                event_record = convert_event_to_timeline_record(
                    event_row,
                    self.hass,
                    export_timestamp
                )
                if event_record:
                    event_records.append(event_record)

            _LOGGER.info("Converted %d events to timeline records", len(event_records))

        # Export statistics for this time range (Phase 5 integration)
        statistics_count = 0
        statistics_error = None
        try:
            if status_callback:
                status_callback("exporting", "Exporting statistics...")
            stats_start, stats_end = statistics_window(start_time, end_time)
            statistics_count = await self.async_export_statistics(stats_start, stats_end)
            _LOGGER.info("Exported %d statistics records for %s to %s", statistics_count, stats_start, stats_end)
            if statistics_count == 0:
                # The window always spans STATISTICS_LOOKBACK complete hours,
                # which HA has compiled; zero rows means something is wrong.
                raise RuntimeError(
                    f"No statistics found for {stats_start} to {stats_end}"
                )

            # Update statistics export sensor
            await self._update_statistics_export_sensor(
                status="success",
                records=statistics_count,
                error=None
            )
        except Exception as err:
            _LOGGER.error("Failed to export statistics: %s", err)
            statistics_error = str(err)
            # Don't fail the entire export if statistics fail - log and continue

            # Update sensor with error
            await self._update_statistics_export_sensor(
                status="failed",
                records=0,
                error=str(err)
            )

        def _query_and_export():
            total_records = 0

            # Get event records and export_timestamp from outer scope
            nonlocal event_records
            nonlocal export_timestamp
            
            # Store the callback reference for use within the executor
            nonlocal status_callback
            
            # Query data in batches
            with recorder.get_session() as session:
                # Check total records for reference
                count_query = text("SELECT COUNT(*) as total FROM states")
                count_result = session.execute(count_query)
                total_count = count_result.scalar()
                _LOGGER.info("Total records in states table: %s", total_count)
                
                
                # Convert our datetime range to Unix timestamps
                start_timestamp = start_time.timestamp()
                end_timestamp = end_time.timestamp()
                
                # Check how many records we have in this time range
                test_query = text("SELECT COUNT(*) as count FROM states WHERE last_updated_ts >= :start_ts AND last_updated_ts < :end_ts")
                test_result = session.execute(test_query, {"start_ts": start_timestamp, "end_ts": end_timestamp})
                test_count = test_result.scalar()
                _LOGGER.info("Records in time range: %s", test_count)
                
                if test_count == 0:
                    _LOGGER.warning("No data found in timestamp range")
                    return 0
                
                # Decide between bulk upload and batch processing
                bulk_upload_threshold = 10000  # Use bulk upload for >10K records
                if use_bulk_upload and test_count > bulk_upload_threshold:
                    _LOGGER.info("Large dataset (%d records), using bulk file upload", test_count)
                    
                    # Check disk space before creating large temp file
                    estimated_file_size = test_count * 400  # ~400 bytes per record
                    estimated_gb = estimated_file_size / (1024**3)
                    
                    # Get available disk space (use HA data directory instead of tmpfs)
                    ha_data_dir = self.hass.config.path()
                    free_space = shutil.disk_usage(ha_data_dir).free
                    free_gb = free_space / (1024**3)
                    
                    _LOGGER.info("Estimated temp file: %.1f GB, Available space: %.1f GB", estimated_gb, free_gb)
                    
                    # Require at least 2x the estimated file size for safety
                    if free_space < (estimated_file_size * 2):
                        error_msg = f"Insufficient disk space! Need ~{estimated_gb:.1f}GB, only {free_gb:.1f}GB available"
                        _LOGGER.error(error_msg)
                        if status_callback:
                            status_callback("failed", error_msg)
                        raise RuntimeError(error_msg)
                    
                    if status_callback:
                        status_callback("exporting", f"Creating {estimated_gb:.1f}GB export file for {test_count:,} records...")
                    return self._bulk_export_via_file(session, start_timestamp, end_timestamp, status_callback, event_records, export_timestamp, registries)
                else:
                    _LOGGER.info("Using batch processing for %d records", test_count)
                    if status_callback:
                        status_callback("exporting", f"Processing {test_count:,} records in batches...")
                    
                # Use proper schema with joins to get entity_id and attributes
                query = text("""
                    SELECT 
                        s.state,
                        s.last_updated_ts,
                        s.last_changed_ts,
                        s.last_reported_ts,
                        s.context_id,
                        s.context_user_id,
                        s.metadata_id,
                        m.entity_id,
                        sa.shared_attrs as attributes
                    FROM states s
                    JOIN states_meta m ON s.metadata_id = m.metadata_id
                    LEFT JOIN state_attributes sa ON s.attributes_id = sa.attributes_id
                    WHERE s.last_updated_ts >= :start_ts 
                    AND s.last_updated_ts < :end_ts
                    ORDER BY s.last_updated_ts
                """)
                
                result = session.execute(
                    query,
                    {
                        "start_ts": start_timestamp,
                        "end_ts": end_timestamp,
                    }
                )
                
                # Immediately materialize all results while session is active
                db_rows = result.fetchall()
                _LOGGER.info("Fetched %d rows from database", len(db_rows))
                
                # Get filtering configuration once before loop
                filters = self.effective_filters()
                filtering_mode = filters.mode
                allowed_entities = filters.entity_patterns
                denied_attributes = filters.denied_attributes
                denied_except = filters.denied_attributes_except
                
                # Debug logging once before processing
                _LOGGER.info("Filtering mode: %s, Allowed entities count: %d", filtering_mode, len(allowed_entities))
                if allowed_entities:
                    _LOGGER.info("First 3 patterns: %s", allowed_entities[:3])
                should_export = _entity_export_filter(filtering_mode, allowed_entities)
                
                # Process results in batches
                rows = []
                row_count = 0
                filtered_count = 0
                for row in db_rows:
                    row_count += 1
                    if row_count % 100000 == 0:  # Only log every 100K records
                        _LOGGER.info("Export progress: %d rows processed", row_count)
                    
                    # Parse attributes JSON
                    attributes = {}
                    if row.attributes:
                        try:
                            attributes = json.loads(row.attributes)
                        except json.JSONDecodeError:
                            _LOGGER.warning("Failed to parse attributes for entity %s", row.entity_id)
                    
                    # Convert timestamps to datetime objects
                    last_updated = datetime.fromtimestamp(row.last_updated_ts, tz=dt_util.UTC) if row.last_updated_ts else None
                    last_changed = datetime.fromtimestamp(row.last_changed_ts, tz=dt_util.UTC) if row.last_changed_ts else last_updated
                    last_reported = datetime.fromtimestamp(row.last_reported_ts, tz=dt_util.UTC) if row.last_reported_ts else None
                    
                    # Extract domain from entity_id (states_meta doesn't have domain column)
                    domain = row.entity_id.split('.')[0] if '.' in row.entity_id else None
                    
                    # Extract unit from attributes for filtering
                    unit_of_measurement = attributes.get('unit_of_measurement')
                    
                    if not should_export(row.entity_id):
                        filtered_count += 1
                        continue  # Skip this entity
                    
                    # Sanitize attributes to remove sensitive data
                    attributes = sanitize_attributes(row.entity_id, attributes, denied_attributes, denied_except)
                    
                    # Extract friendly_name
                    friendly_name = attributes.get('friendly_name', row.entity_id)

                    # Get entity metadata (labels and areas)
                    entity_metadata = get_entity_metadata(self.hass, row.entity_id, registries)

                    # Compute time-based features for ML
                    time_features = compute_time_features(last_changed, last_updated) if last_changed else {}

                    # PHASE 1: Extract domain-specific features
                    domain_features = extract_domain_features(
                        entity_id=row.entity_id,
                        state=row.state,
                        attributes=attributes,
                        domain=domain,
                        area_name=entity_metadata.get("area_name")
                    )

                    # PHASE 2: Cyclic time encoding for ML
                    cyclic_time = encode_cyclic_time(last_changed) if last_changed else {}

                    # PHASE 2: Occupancy inference (placeholder - needs historical data)
                    # TODO: Implement lookback for recent motion/CO2/power data
                    occupancy_score = None
                    occupancy_confidence = None
                    # For now, we'll compute occupancy in a future enhancement that has
                    # access to recent history within the export window

                    # Create BigQuery row (convert datetime objects to ISO strings)
                    lc_iso = last_changed.isoformat() if last_changed else None
                    bq_row = _build_state_record(
                        row=row,
                        attributes=attributes,
                        last_changed_iso=lc_iso,
                        last_updated_iso=last_updated.isoformat() if last_updated else None,
                        domain=domain,
                        friendly_name=friendly_name,
                        unit_of_measurement=unit_of_measurement,
                        entity_metadata=entity_metadata,
                        time_features=time_features,
                        domain_features=domain_features,
                        cyclic_time=cyclic_time,
                        occupancy_score=occupancy_score,
                        occupancy_confidence=occupancy_confidence,
                        export_timestamp=export_timestamp,
                    )

                    rows.append(bq_row)
                    
                    # Insert batch when we reach the batch size
                    if len(rows) >= DEFAULT_BATCH_SIZE:
                        if status_callback:
                            batch_num = (total_records // DEFAULT_BATCH_SIZE) + 1
                            status_callback("uploading", f"Uploading batch {batch_num} ({total_records + len(rows):,} records processed)")
                        self._insert_batch(rows)
                        total_records += len(rows)
                        rows = []
                
                _LOGGER.info("Entity filtering: %d rows processed, %d filtered out, %d remaining for export", row_count, filtered_count, row_count - filtered_count)

                # Merge event records with state records
                if event_records:
                    _LOGGER.info("Merging %d event records with state records", len(event_records))
                    # Add event records to the batch
                    for event_record in event_records:
                        rows.append(event_record)

                        # Insert batch if we reached the batch size
                        if len(rows) >= DEFAULT_BATCH_SIZE:
                            if status_callback:
                                batch_num = (total_records // DEFAULT_BATCH_SIZE) + 1
                                status_callback("uploading", f"Uploading batch {batch_num} ({total_records + len(rows):,} records)")
                            self._insert_batch(rows)
                            total_records += len(rows)
                            rows = []

                # Insert remaining rows (both states and events)
                if rows:
                    self._insert_batch(rows)
                    total_records += len(rows)

                _LOGGER.info("Export completed with %d total records (%d states + %d events + %d statistics)",
                           total_records + statistics_count, row_count - filtered_count, len(event_records), statistics_count)
            return total_records + statistics_count
        
        # Pre-fetch registries on the event loop for thread-safe access
        registries = prefetch_registries(self.hass)

        # Run in executor to avoid blocking
        return await self.hass.async_add_executor_job(_query_and_export)

    def _bulk_export_via_file(self, session, start_timestamp: float, end_timestamp: float, status_callback = None, event_records: list = None, export_timestamp: str = None, registries: dict = None) -> int:
        """Export large datasets using JSONL file upload to BigQuery with MERGE deduplication.

        Args:
            session: Database session
            start_timestamp: Start timestamp
            end_timestamp: End timestamp
            status_callback: Optional callback for status updates
            event_records: Optional list of event records to merge with states
            export_timestamp: Export timestamp to use (if None, generates new one)

        Returns:
            Number of records exported
        """
        if event_records is None:
            event_records = []

        if export_timestamp is None:
            export_timestamp = dt_util.utcnow().isoformat()

        _LOGGER.info("Starting bulk export via file with MERGE deduplication (%d event records)", len(event_records))

        # last_changed dates of the staged rows, for MERGE partition pruning
        partition_dates: set[str] = set()

        temp_file_path = None
        try:
            # Create temporary JSONL file in HA data directory instead of tmpfs
            ha_data_dir = self.hass.config.path()
            with tempfile.NamedTemporaryFile(mode='w', suffix='.jsonl', delete=False, dir=ha_data_dir) as temp_file:
                temp_file_path = temp_file.name
                
                # Set restrictive permissions (owner read/write only)
                os.chmod(temp_file_path, 0o600)
                
                # On MariaDB/MySQL the optimizer drives this join from states_meta
                # (one index range per entity) and materializes the whole result,
                # attributes included, in a temp table to sort it. Scanning the
                # last_updated_ts index reads rows in insert order with no sort.
                index_hint = (
                    "FORCE INDEX (ix_states_last_updated_ts)"
                    if session.get_bind().dialect.name in ("mysql", "mariadb")
                    else ""
                )
                query = text(f"""
                    SELECT 
                        s.state,
                        s.last_updated_ts,
                        s.last_changed_ts,
                        s.last_reported_ts,
                        s.context_id,
                        s.context_user_id,
                        s.metadata_id,
                        m.entity_id,
                        sa.shared_attrs as attributes
                    FROM states s {index_hint}
                    JOIN states_meta m ON s.metadata_id = m.metadata_id
                    LEFT JOIN state_attributes sa ON s.attributes_id = sa.attributes_id
                    WHERE s.last_updated_ts >= :start_ts 
                    AND s.last_updated_ts < :end_ts
                    ORDER BY s.last_updated_ts
                """)
                
                # Stream rows (server-side cursor): a 7-day chunk is ~3M rows with
                # attributes, too large to buffer in HA's memory before writing.
                result = session.execute(
                    query.execution_options(stream_results=True),
                    {"start_ts": start_timestamp, "end_ts": end_timestamp},
                )
                
                # Write records to JSONL file
                record_count = 0
                filtered_count = 0
                
                # Get filtering configuration once before loop
                filters = self.effective_filters()
                filtering_mode = filters.mode
                allowed_entities = filters.entity_patterns
                denied_attributes = filters.denied_attributes
                denied_except = filters.denied_attributes_except
                
                # Debug logging once before processing
                _LOGGER.info("Filtering mode: %s, Allowed entities count: %d", filtering_mode, len(allowed_entities))
                if allowed_entities:
                    _LOGGER.info("First 3 patterns: %s", allowed_entities[:3])
                should_export = _entity_export_filter(filtering_mode, allowed_entities)
                
                for row in result:
                    record_count += 1
                    if record_count % 100000 == 0:  # Log every 100K records
                        if status_callback:
                            status_callback("exporting", f"Processing {record_count:,} records...")
                        _LOGGER.info("Export progress: %d records processed, %d filtered", record_count, filtered_count)
                    
                    # Parse attributes JSON
                    attributes = {}
                    if row.attributes:
                        try:
                            attributes = json.loads(row.attributes)
                        except json.JSONDecodeError:
                            _LOGGER.warning("Failed to parse attributes for entity %s", row.entity_id)
                    
                    # Convert timestamps to datetime objects then to ISO strings
                    last_updated = datetime.fromtimestamp(row.last_updated_ts, tz=dt_util.UTC) if row.last_updated_ts else None
                    last_changed = datetime.fromtimestamp(row.last_changed_ts, tz=dt_util.UTC) if row.last_changed_ts else last_updated
                    
                    # Extract domain from entity_id
                    domain = row.entity_id.split('.')[0] if '.' in row.entity_id else None
                    
                    # Extract unit from attributes for filtering
                    unit_of_measurement = attributes.get('unit_of_measurement')
                    
                    if not should_export(row.entity_id):
                        filtered_count += 1
                        continue  # Skip this entity
                    
                    # Sanitize attributes to remove sensitive data
                    attributes = sanitize_attributes(row.entity_id, attributes, denied_attributes, denied_except)
                    
                    # Extract friendly_name
                    friendly_name = attributes.get('friendly_name', row.entity_id)

                    # Get entity metadata (labels and areas)
                    entity_metadata = get_entity_metadata(self.hass, row.entity_id, registries)

                    # Compute time-based features for ML
                    time_features = compute_time_features(last_changed, last_updated) if last_changed else {}

                    # PHASE 1: Extract domain-specific features
                    domain_features = extract_domain_features(
                        entity_id=row.entity_id,
                        state=row.state,
                        attributes=attributes,
                        domain=domain,
                        area_name=entity_metadata.get("area_name")
                    )

                    # PHASE 2: Cyclic time encoding for ML
                    cyclic_time = encode_cyclic_time(last_changed) if last_changed else {}

                    # PHASE 2: Occupancy inference (placeholder - needs historical data)
                    occupancy_score = None
                    occupancy_confidence = None

                    # Create record for JSONL file
                    lc_iso = last_changed.isoformat() if last_changed else None
                    record = _build_state_record(
                        row=row,
                        attributes=attributes,
                        last_changed_iso=lc_iso,
                        last_updated_iso=last_updated.isoformat() if last_updated else None,
                        domain=domain,
                        friendly_name=friendly_name,
                        unit_of_measurement=unit_of_measurement,
                        entity_metadata=entity_metadata,
                        time_features=time_features,
                        domain_features=domain_features,
                        cyclic_time=cyclic_time,
                        occupancy_score=occupancy_score,
                        occupancy_confidence=occupancy_confidence,
                        export_timestamp=export_timestamp,
                    )

                    # Write as JSONL (one JSON object per line)
                    temp_file.write(json.dumps(record) + '\n')
                    partition_dates.update(partition_dates_for([record]))

                _LOGGER.info("Entity filtering: %d rows processed, %d filtered out, %d written to file", record_count + filtered_count, filtered_count, record_count)

                # Append event records to the JSONL file
                if event_records:
                    _LOGGER.info("Writing %d event records to file", len(event_records))
                    for event_record in event_records:
                        temp_file.write(json.dumps(event_record) + '\n')
                        record_count += 1
                    partition_dates.update(partition_dates_for(event_records))
            
            # Create temporary table name for bulk import
            temp_table_id = f"temp_bulk_export_{int(dt_util.utcnow().timestamp())}"
            temp_table_ref = self._client.dataset(self._table_ref.dataset_id).table(temp_table_id)
            
            try:
                # Create temporary table with same schema
                temp_table = bigquery.Table(temp_table_ref)
                temp_table.schema = self._client.get_table(self._table_ref).schema
                temp_table = self._client.create_table(temp_table)
                
                # Upload file to temporary table
                if status_callback:
                    status_callback("uploading", f"Uploading {record_count:,} records to temporary table...")
                
                job_config = bigquery.LoadJobConfig(
                    source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
                    write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
                    create_disposition=bigquery.CreateDisposition.CREATE_NEVER,
                )
                
                with open(temp_file_path, 'rb') as source_file:
                    load_job = self._client.load_table_from_file(
                        source_file,
                        temp_table_ref,
                        job_config=job_config
                    )
                
                # Wait for the load job to complete
                if status_callback:
                    status_callback("processing", "Waiting for BigQuery to process upload...")
                load_job.result()
                
                if load_job.errors:
                    _LOGGER.error("BigQuery load job errors: %s", load_job.errors)
                    raise RuntimeError(f"BigQuery load job failed: {load_job.errors}")
                
                # MERGE from temp table to main table (deduplication)
                if status_callback:
                    status_callback("merging", f"Merging {record_count:,} records with deduplication...")

                merge_query = build_merge_query(
                    target_project=self._table_ref.project,
                    target_dataset=self._table_ref.dataset_id,
                    target_table=self._table_ref.table_id,
                    source_project=temp_table_ref.project,
                    source_dataset=temp_table_ref.dataset_id,
                    source_table=temp_table_ref.table_id,
                    partition_dates=sorted(partition_dates),
                )

                # Execute MERGE query
                merge_job_config = bigquery.QueryJobConfig(maximum_bytes_billed=DEFAULT_MAX_BYTES_BILLED)
                merge_job = self._client.query(merge_query, job_config=merge_job_config)
                merge_job.result()
                
                # Get merge statistics if available
                if hasattr(merge_job, 'dml_stats') and merge_job.dml_stats:
                    inserted_rows = merge_job.dml_stats.inserted_row_count
                    _LOGGER.info("Bulk export completed: %d records processed, %d new rows inserted", record_count, inserted_rows)
                    if status_callback:
                        duplicates_skipped = record_count - inserted_rows
                        status_callback("completed", f"Merged {record_count:,} records: {inserted_rows} new, {duplicates_skipped} duplicates skipped")
                else:
                    _LOGGER.info("Bulk export completed: %d records processed", record_count)
                    if status_callback:
                        status_callback("completed", f"Merged {record_count:,} records with deduplication")
                return record_count
                
            finally:
                # Clean up temporary table
                try:
                    self._client.delete_table(temp_table_ref)
                except Exception as cleanup_err:
                    _LOGGER.warning("Failed to clean up temp table: %s", cleanup_err)
            
        except Exception as err:
            _LOGGER.error("Error during bulk export: %s", err, exc_info=True)
            raise
        finally:
            # Clean up temporary file - ensure robust cleanup
            if temp_file_path and os.path.exists(temp_file_path):
                try:
                    os.unlink(temp_file_path)
                except OSError as cleanup_err:
                    _LOGGER.error("Error cleaning up temporary file %s: %s", temp_file_path, cleanup_err)

    def _insert_batch(self, rows: list[dict[str, Any]]) -> None:
        """Insert a batch of rows into BigQuery with deduplication."""
        try:
            # Create a temporary table name for this batch
            temp_table_id = f"temp_export_{int(dt_util.utcnow().timestamp())}"
            temp_table_ref = self._client.dataset(self._table_ref.dataset_id).table(temp_table_id)
            
            # Create temporary table with same schema
            temp_table = bigquery.Table(temp_table_ref)
            temp_table.schema = self._client.get_table(self._table_ref).schema
            temp_table = self._client.create_table(temp_table)
            
            try:
                # Insert rows into temporary table
                errors = self._client.insert_rows_json(
                    temp_table_ref,
                    rows,
                    ignore_unknown_values=True
                )
                
                if errors:
                    _LOGGER.error("BigQuery temp table insert errors: %s", errors)
                    raise RuntimeError(f"BigQuery temp table insert errors: {errors}")
                
                # MERGE from temp table to main table (deduplication)
                merge_query = build_merge_query(
                    target_project=self._table_ref.project,
                    target_dataset=self._table_ref.dataset_id,
                    target_table=self._table_ref.table_id,
                    source_project=temp_table_ref.project,
                    source_dataset=temp_table_ref.dataset_id,
                    source_table=temp_table_ref.table_id,
                    partition_dates=partition_dates_for(rows),
                )

                # Execute MERGE query
                merge_job_config = bigquery.QueryJobConfig(maximum_bytes_billed=DEFAULT_MAX_BYTES_BILLED)
                query_job = self._client.query(merge_query, job_config=merge_job_config)
                query_job.result()
                
                
            finally:
                # Clean up temporary table
                self._client.delete_table(temp_table_ref)
            
        except Exception as err:
            _LOGGER.error("Error inserting batch to BigQuery: %s", err, exc_info=True)
            raise

    async def async_test_connection(self) -> bool:
        """Test the BigQuery connection."""
        def _test():
            try:
                if not self._client:
                    raise RuntimeError("BigQuery client not initialized")
                
                # Test by listing datasets
                datasets = list(self._client.list_datasets(max_results=1))
                _LOGGER.info("BigQuery connection test successful")
                return True
                
            except Exception as err:
                _LOGGER.error("BigQuery connection test failed: %s", err)
                return False
        
        return await self.hass.async_add_executor_job(_test)

    def get_export_status(self) -> dict[str, Any]:
        """Get the current export status."""
        return {
            "last_export": self.config.get(CONF_LAST_EXPORT_TIME),
            "project_id": self.config[CONF_PROJECT_ID],
            "dataset_id": self.config[CONF_DATASET_ID],
            "table_id": self.config.get(CONF_TABLE_ID, DEFAULT_TABLE_ID),
            "connection_status": "connected" if self._client else "disconnected",
        }

    async def async_check_database_retention(self):
        """Query the recorder database to check data retention."""
        def _query_database():
            import time
            try:
                _LOGGER.info("DB retention: getting recorder instance...")
                recorder = get_instance(self.hass)
                if not recorder:
                    _LOGGER.error("Recorder instance not available")
                    return None

                _LOGGER.info("DB retention: opening session, running COUNT(*) on states...")
                t0 = time.monotonic()
                # Get database session
                with recorder.get_session() as session:
                    # Get record count (works on both SQLite and MySQL)
                    count_query = text("SELECT COUNT(*) FROM states")
                    count_result = session.execute(count_query).fetchone()
                    estimated_records = count_result[0] if count_result else 0

                    _LOGGER.info("DB retention: COUNT(*) = %s (took %.1fs)", estimated_records, time.monotonic() - t0)

                    if estimated_records == 0:
                        _LOGGER.warning("States table appears to be empty")
                        return None

                    # Get date range via MIN/MAX
                    _LOGGER.info("DB retention: running MIN/MAX on last_updated_ts...")
                    t0 = time.monotonic()
                    query = text("""
                        SELECT
                            MIN(last_updated_ts) as oldest_ts,
                            MAX(last_updated_ts) as newest_ts
                        FROM states
                        WHERE last_updated_ts IS NOT NULL
                        LIMIT 1
                    """)

                    result = session.execute(query).fetchone()
                    _LOGGER.info("DB retention: MIN/MAX done (took %.1fs), result: %s", time.monotonic() - t0, result)

                    if result and result[0] is not None and result[1] is not None:
                        # Convert timestamps to dates
                        from datetime import datetime
                        oldest_ts = result[0]
                        newest_ts = result[1]

                        oldest_date = datetime.fromtimestamp(oldest_ts).date()
                        newest_date = datetime.fromtimestamp(newest_ts).date()
                        days_of_data = (newest_date - oldest_date).days

                        _LOGGER.info("Converted dates: %s to %s (%s days)", oldest_date, newest_date, days_of_data)

                        # Return tuple with estimated count
                        return (oldest_date, newest_date, days_of_data, estimated_records)
                    else:
                        _LOGGER.error("Query returned NULL timestamps - trying datetime column")
                        # Fallback to datetime column (works on SQLite and MySQL)
                        fallback_query = text("""
                            SELECT
                                MIN(last_updated) as oldest_date,
                                MAX(last_updated) as newest_date
                            FROM states
                            WHERE last_updated IS NOT NULL
                            LIMIT 1
                        """)
                        fallback_result = session.execute(fallback_query).fetchone()
                        _LOGGER.info("Fallback query result: %s", fallback_result)

                        if fallback_result and fallback_result[0] is not None:
                            from datetime import datetime as dt_cls
                            fb_oldest = fallback_result[0] if isinstance(fallback_result[0], datetime) else dt_cls.fromisoformat(str(fallback_result[0]))
                            fb_newest = fallback_result[1] if isinstance(fallback_result[1], datetime) else dt_cls.fromisoformat(str(fallback_result[1]))
                            fb_days = (fb_newest.date() - fb_oldest.date()).days if hasattr(fb_newest, 'date') else 0
                            return (fb_oldest.date() if hasattr(fb_oldest, 'date') else fb_oldest, fb_newest.date() if hasattr(fb_newest, 'date') else fb_newest, fb_days, estimated_records)
                        else:
                            _LOGGER.error("Both timestamp and datetime queries failed")
                            return None

            except Exception as err:
                _LOGGER.error("Error querying database: %s", err, exc_info=True)
                return None

        return await self.hass.async_add_executor_job(_query_database)

    async def async_check_statistics_retention(self):
        """Query the statistics table to check long-term stats retention."""
        def _query_statistics():
            import time
            try:
                _LOGGER.info("Statistics retention: running MIN/MAX/COUNT on statistics table...")
                t0 = time.monotonic()
                recorder = get_instance(self.hass)
                if not recorder:
                    _LOGGER.error("Recorder instance not available")
                    return None

                with recorder.get_session() as session:
                    # Check statistics table
                    stats_query = text("""
                        SELECT
                            MIN(start_ts) as oldest_ts,
                            MAX(start_ts) as newest_ts,
                            COUNT(*) as total_records
                        FROM statistics
                        WHERE start_ts IS NOT NULL
                    """)

                    result = session.execute(stats_query).fetchone()
                    _LOGGER.info("Statistics retention: query done in %.1fs", time.monotonic() - t0)

                    if result and result[0] is not None:
                        from datetime import datetime
                        oldest_ts = result[0]
                        newest_ts = result[1]
                        total_records = result[2]

                        oldest_date = datetime.fromtimestamp(oldest_ts).date()
                        newest_date = datetime.fromtimestamp(newest_ts).date()
                        days_of_data = (newest_date - oldest_date).days

                        _LOGGER.info("Statistics table: %s to %s (%s days, %s records)", oldest_date, newest_date, days_of_data, total_records)

                        return (oldest_date, newest_date, days_of_data, total_records)
                    else:
                        _LOGGER.warning("Statistics table is empty or has no valid timestamps")
                        return None

            except Exception as err:
                _LOGGER.error("Error querying statistics table: %s", err, exc_info=True)
                return None

        return await self.hass.async_add_executor_job(_query_statistics)

    async def async_export_statistics(
        self,
        start_time: datetime,
        end_time: datetime,
        batch_size: int = 5000
    ) -> int:
        """Export hourly statistics with start_ts in [start_time, end_time) to BigQuery.

        Loads at most STATISTICS_MAX_WINDOW at a time into a staging table and
        MERGEs it into statistics_data, so re-exporting a range is idempotent.
        Raises on failure.

        Args:
            start_time: Start of export window
            end_time: End of export window
            batch_size: Unused; kept for service-call compatibility

        Returns:
            Number of records exported
        """
        total = 0
        window_start = start_time
        while window_start < end_time:
            window_end = min(window_start + STATISTICS_MAX_WINDOW, end_time)
            total += await self.hass.async_add_executor_job(
                self._export_statistics_window, window_start, window_end
            )
            window_start = window_end
        return total

    def _export_statistics_window(self, start_time: datetime, end_time: datetime) -> int:
        """Query one statistics window from the recorder and MERGE it into BigQuery."""
        _LOGGER.info("Exporting statistics from %s to %s", start_time, end_time)

        recorder = get_instance(self.hass)
        if not recorder:
            raise RuntimeError("Recorder instance not available")

        query = text("""
            SELECT
                s.created_ts,
                s.start_ts,
                s.mean,
                s.min,
                s.max,
                s.sum,
                s.state,
                s.last_reset_ts,
                m.statistic_id,
                m.source,
                m.unit_of_measurement,
                m.has_mean,
                m.has_sum,
                m.name as friendly_name
            FROM statistics s
            INNER JOIN statistics_meta m ON s.metadata_id = m.id
            WHERE s.start_ts >= :start_ts
              AND s.start_ts < :end_ts
        """)

        export_timestamp = dt_util.utcnow().isoformat()
        export_batch_id = f"{start_time.strftime('%Y%m%d_%H%M%S')}_{end_time.strftime('%Y%m%d_%H%M%S')}"

        with recorder.get_session() as session:
            results = session.execute(
                query, {"start_ts": start_time.timestamp(), "end_ts": end_time.timestamp()}
            ).fetchall()
            rows = [_build_statistics_row(r, export_timestamp, export_batch_id) for r in results]

        if not rows:
            _LOGGER.info("No statistics found in time range")
            return 0

        _LOGGER.info("Found %s statistics records to export", len(rows))

        target = self._client.get_table(
            f"{self.config[CONF_PROJECT_ID]}.{self.config[CONF_DATASET_ID]}.statistics_data"
        )
        staging_ref = bigquery.TableReference(
            bigquery.DatasetReference(target.project, target.dataset_id),
            f"temp_statistics_{int(dt_util.utcnow().timestamp() * 1000)}",
        )

        try:
            load_job = self._client.load_table_from_json(
                rows,
                staging_ref,
                job_config=bigquery.LoadJobConfig(
                    schema=target.schema,
                    write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
                ),
            )
            load_job.result()
            if load_job.errors:
                raise RuntimeError(f"Statistics load job failed: {load_job.errors}")

            # Rows written before start_ts was stored as UTC carry Chicago wall
            # time, up to a day earlier than the true date: widen the lower bound.
            dates = sorted({r["start_ts"][:10] for r in rows})
            partition_start = (datetime.fromisoformat(dates[0]) - timedelta(days=1)).strftime("%Y-%m-%d")
            merge_query = build_statistics_merge_query(
                target_project=target.project,
                target_dataset=target.dataset_id,
                target_table=target.table_id,
                source_project=staging_ref.project,
                source_dataset=staging_ref.dataset_id,
                source_table=staging_ref.table_id,
                partition_start=partition_start,
                partition_end=dates[-1],
            )
            merge_job = self._client.query(
                merge_query,
                job_config=bigquery.QueryJobConfig(maximum_bytes_billed=DEFAULT_MAX_BYTES_BILLED),
            )
            merge_job.result()
        finally:
            self._client.delete_table(staging_ref, not_found_ok=True)

        _LOGGER.info("Statistics export complete: %s records merged", len(rows))
        return len(rows)

    async def async_backfill_statistics(
        self,
        start_year: int = 2013,
        end_year: int | None = None,
        dry_run: bool = False,
        checkpoint_year: int | None = None
    ) -> dict[str, Any]:
        """Backfill historical statistics data to BigQuery in yearly chunks.

        This method exports statistics data year-by-year to avoid overwhelming
        the system with a 12-year query. It supports pause/resume via checkpoints.

        Args:
            start_year: First year to export (default 2013)
            end_year: Last year to export (default current year)
            dry_run: If True, log what would be exported without uploading
            checkpoint_year: Resume from this year (skip earlier years)

        Returns:
            Dictionary with backfill results:
            - total_records: Total records exported
            - years_completed: List of years successfully exported
            - years_failed: List of years that failed
            - duration_seconds: Total execution time
            - last_completed_year: Last year successfully exported (for resume)
        """
        from datetime import datetime, timezone
        import time

        if end_year is None:
            end_year = datetime.now().year

        _LOGGER.info("Starting statistics backfill: %s-%s", start_year, end_year)
        if dry_run:
            _LOGGER.info("DRY RUN MODE - No data will be uploaded to BigQuery")
        if checkpoint_year:
            _LOGGER.info("Resuming from checkpoint: %s", checkpoint_year)

        results = {
            "total_records": 0,
            "years_completed": [],
            "years_failed": [],
            "duration_seconds": 0,
            "last_completed_year": None,
            "dry_run": dry_run
        }

        start_time = time.time()

        try:
            for year in range(start_year, end_year + 1):
                # Skip years before checkpoint
                if checkpoint_year and year < checkpoint_year:
                    _LOGGER.info("Skipping %s (before checkpoint)", year)
                    continue

                # Define year boundaries
                year_start = datetime(year, 1, 1, tzinfo=timezone.utc)
                year_end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)

                # Generate batch ID for tracking
                batch_id = f"backfill_{year}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

                _LOGGER.info("=" * 60)
                _LOGGER.info("Year %s - Batch ID: %s", year, batch_id)
                _LOGGER.info("=" * 60)

                if dry_run:
                    # In dry-run, just count records
                    def _count_records():
                        try:
                            recorder = get_instance(self.hass)
                            if not recorder:
                                return 0

                            with recorder.get_session() as session:
                                count_query = text("""
                                    SELECT COUNT(*) as record_count
                                    FROM statistics s
                                    INNER JOIN statistics_meta m ON s.metadata_id = m.id
                                    WHERE s.start_ts >= :start_ts
                                      AND s.start_ts < :end_ts
                                """)

                                # Convert datetime to Unix timestamp (same as export method)
                                start_ts = year_start.timestamp()
                                end_ts = year_end.timestamp()

                                result = session.execute(
                                    count_query,
                                    {"start_ts": start_ts, "end_ts": end_ts}
                                ).fetchone()

                                return result[0] if result else 0
                        except Exception as err:
                            _LOGGER.error("Error counting records for %s: %s", year, err)
                            return 0

                    record_count = await self.hass.async_add_executor_job(_count_records)
                    _LOGGER.info("DRY RUN: Would export %s records for %s", record_count, year)
                    results["total_records"] += record_count
                    results["years_completed"].append(year)

                else:
                    # Actually export the data
                    try:
                        records_exported = await self.async_export_statistics(
                            start_time=year_start,
                            end_time=year_end,
                            batch_size=5000
                        )

                        if records_exported > 0:
                            results["total_records"] += records_exported
                            results["years_completed"].append(year)
                            results["last_completed_year"] = year
                            _LOGGER.info("Year %s complete: %s records exported", year, records_exported)
                        else:
                            _LOGGER.warning("Year %s exported 0 records (may be empty or error)", year)
                            results["years_completed"].append(year)
                            results["last_completed_year"] = year

                    except Exception as err:
                        _LOGGER.error("Year %s failed: %s", year, err, exc_info=True)
                        results["years_failed"].append(year)
                        # Don't stop - continue with next year
                        continue

            # Calculate duration
            results["duration_seconds"] = int(time.time() - start_time)

            # Summary
            _LOGGER.info("=" * 60)
            _LOGGER.info("BACKFILL SUMMARY")
            _LOGGER.info("=" * 60)
            _LOGGER.info("Total Records: %s", results['total_records'])
            _LOGGER.info("Years Completed: %s/%s", len(results['years_completed']), end_year - start_year + 1)
            _LOGGER.info("Years Failed: %s", len(results['years_failed']))
            _LOGGER.info("Duration: %s seconds (%.1f minutes)", results['duration_seconds'], results['duration_seconds'] / 60)

            if results["years_failed"]:
                _LOGGER.warning("Failed years: %s", results['years_failed'])
                _LOGGER.warning("To retry failed years, run with: checkpoint_year=%s", results['years_failed'][0])

            if results["last_completed_year"]:
                _LOGGER.info("Last completed year: %s", results['last_completed_year'])

            if dry_run:
                _LOGGER.info("DRY RUN COMPLETE - No data was uploaded")
            else:
                _LOGGER.info("BACKFILL COMPLETE")

            return results

        except Exception as err:
            _LOGGER.error("Backfill failed: %s", err, exc_info=True)
            results["duration_seconds"] = int(time.time() - start_time)
            results["error"] = str(err)
            return results

    async def async_analyze_export_status(self):
        """Analyze what's been exported vs what's available in local database.

        Returns dict with:
        - local_oldest, local_newest, local_days, local_records
        - bigquery_oldest, bigquery_newest, bigquery_days, bigquery_records
        - gap_before (missing data before BigQuery range)
        - gap_after (missing data after BigQuery range)
        - coverage_percent
        """
        def _analyze():
            try:
                # Query local database
                recorder = get_instance(self.hass)
                if not recorder:
                    return None

                with recorder.get_session() as session:
                    # Use timestamp columns (works on SQLite and MySQL)
                    local_query = text("""
                        SELECT
                            MIN(last_updated_ts) as oldest_ts,
                            MAX(last_updated_ts) as newest_ts
                        FROM states
                        WHERE last_updated_ts IS NOT NULL
                    """)
                    ts_result = session.execute(local_query).fetchone()

                    # Get record count (works on both SQLite and MySQL)
                    count_query = text("SELECT COUNT(*) FROM states")
                    count_result = session.execute(count_query).fetchone()
                    local_records = count_result[0] if count_result else 0

                    if ts_result and ts_result[0] is not None:
                        oldest_date = datetime.fromtimestamp(ts_result[0]).date()
                        newest_date = datetime.fromtimestamp(ts_result[1]).date()
                        days_of_data = (newest_date - oldest_date).days
                        local_result = (oldest_date, newest_date, days_of_data, local_records)
                    else:
                        local_result = None

                # Query BigQuery
                bq_query = f"""
                    SELECT
                        DATE(MIN(last_changed)) as oldest_date,
                        DATE(MAX(last_changed)) as newest_date,
                        DATE_DIFF(DATE(MAX(last_changed)), DATE(MIN(last_changed)), DAY) as days_of_data,
                        COUNT(*) as total_records
                    FROM {self._fq_table}
                    WHERE record_type = 'state' OR record_type IS NULL
                """

                job_config = bigquery.QueryJobConfig(maximum_bytes_billed=DEFAULT_MAX_BYTES_BILLED)
                query_job = self._client.query(bq_query, job_config=job_config)
                bq_result = list(query_job.result())[0]

                if not local_result or not bq_result:
                    return None

                # Calculate gaps
                local_oldest = local_result[0]
                local_newest = local_result[1]
                bq_oldest = bq_result['oldest_date']
                bq_newest = bq_result['newest_date']

                # Check for None values before comparison
                if not local_oldest or not local_newest or not bq_oldest or not bq_newest:
                    _LOGGER.warning("Cannot calculate gaps: Missing date values (local: %s-%s, bq: %s-%s)",
                                   local_oldest, local_newest, bq_oldest, bq_newest)
                    return None

                gap_before_days = (bq_oldest - local_oldest).days if bq_oldest > local_oldest else 0
                gap_after_days = (local_newest - bq_newest).days if local_newest > bq_newest else 0

                # Calculate coverage
                local_days = local_result[2]
                bq_days = bq_result['days_of_data']
                coverage_percent = (bq_days / local_days * 100) if local_days > 0 else 0

                return {
                    'local_oldest': str(local_oldest),
                    'local_newest': str(local_newest),
                    'local_days': local_result[2],
                    'local_records': local_result[3],
                    'bigquery_oldest': str(bq_oldest),
                    'bigquery_newest': str(bq_newest),
                    'bigquery_days': bq_days,
                    'bigquery_records': bq_result['total_records'],
                    'gap_before_days': gap_before_days,
                    'gap_after_days': gap_after_days,
                    'coverage_percent': round(coverage_percent, 1),
                    'can_backfill': gap_before_days > 0 or gap_after_days > 0
                }

            except Exception as err:
                _LOGGER.error("Error analyzing export status: %s", err, exc_info=True)
                return None

        return await self.hass.async_add_executor_job(_analyze)

    async def async_find_data_gaps(self, min_gap_hours: int = 4):
        """Find gaps in exported data where local DB has data but BigQuery doesn't.

        Args:
            min_gap_hours: Minimum gap size in hours to report (default 4)

        Returns list of gaps: [{'start': datetime, 'end': datetime, 'hours': int, 'estimated_records': int}]
        """
        def _find_gaps():
            try:
                # Get BigQuery date range
                bq_query = f"""
                    SELECT
                        DATE(MIN(last_changed)) as oldest_date,
                        DATE(MAX(last_changed)) as newest_date
                    FROM {self._fq_table}
                    WHERE record_type = 'state' OR record_type IS NULL
                """
                job_config = bigquery.QueryJobConfig(maximum_bytes_billed=DEFAULT_MAX_BYTES_BILLED)
                query_job = self._client.query(bq_query, job_config=job_config)
                bq_result = list(query_job.result())[0]
                bq_oldest = bq_result['oldest_date']
                bq_newest = bq_result['newest_date']

                # Query local database for gaps
                recorder = get_instance(self.hass)
                if not recorder:
                    return None

                with recorder.get_session() as session:
                    # Find data before BigQuery range
                    gap_before_query = text("""
                        SELECT
                            DATE(MIN(last_updated)) as gap_start,
                            DATE(MAX(last_updated)) as gap_end,
                            COUNT(*) as records
                        FROM states
                        WHERE DATE(last_updated) < :bq_oldest
                    """)
                    gap_before = session.execute(gap_before_query, {'bq_oldest': bq_oldest}).fetchone()

                    # Find data after BigQuery range
                    gap_after_query = text("""
                        SELECT
                            DATE(MIN(last_updated)) as gap_start,
                            DATE(MAX(last_updated)) as gap_end,
                            COUNT(*) as records
                        FROM states
                        WHERE DATE(last_updated) > :bq_newest
                    """)
                    gap_after = session.execute(gap_after_query, {'bq_newest': bq_newest}).fetchone()

                    gaps = []

                    # Gap before BigQuery data
                    if gap_before and gap_before[2] > 0:
                        gap_days = (bq_oldest - gap_before[0]).days
                        if gap_days * 24 >= min_gap_hours:
                            gaps.append({
                                'type': 'before',
                                'start': str(gap_before[0]),
                                'end': str(gap_before[1]),
                                'days': gap_days,
                                'estimated_records': gap_before[2]
                            })

                    # Gap after BigQuery data
                    if gap_after and gap_after[2] > 0:
                        gap_days = (gap_after[1] - bq_newest).days
                        if gap_days * 24 >= min_gap_hours:
                            gaps.append({
                                'type': 'after',
                                'start': str(gap_after[0]),
                                'end': str(gap_after[1]),
                                'days': gap_days,
                                'estimated_records': gap_after[2]
                            })

                    return gaps

            except Exception as err:
                _LOGGER.error("Error finding data gaps: %s", err, exc_info=True)
                return None

        return await self.hass.async_add_executor_job(_find_gaps)

    async def async_estimate_backfill(self, start_date: str, end_date: str):
        """Estimate the size and time for a backfill operation.

        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)

        Returns dict with estimates
        """
        def _estimate():
            try:
                recorder = get_instance(self.hass)
                if not recorder:
                    return None

                with recorder.get_session() as session:
                    # Count records in date range
                    estimate_query = text("""
                        SELECT
                            COUNT(*) as total_records,
                            COUNT(DISTINCT entity_id) as unique_entities,
                            COUNT(DISTINCT DATE(last_updated)) as days_of_data
                        FROM states
                        WHERE DATE(last_updated) >= :start_date
                          AND DATE(last_updated) <= :end_date
                    """)
                    result = session.execute(estimate_query, {
                        'start_date': start_date,
                        'end_date': end_date
                    }).fetchone()

                    if not result:
                        return None

                    total_records = result[0]
                    unique_entities = result[1]
                    days_of_data = result[2]

                    # Estimate processing time (rough: 10K records/minute)
                    estimated_minutes = (total_records / 10000) * 1.0
                    estimated_hours = estimated_minutes / 60

                    # Estimate BigQuery storage cost ($0.02/GB, ~1KB per record)
                    estimated_size_gb = (total_records * 1024) / (1024 ** 3)
                    estimated_storage_cost = estimated_size_gb * 0.02

                    # Estimate query cost ($5/TB, typically scan 10% of data)
                    estimated_query_cost_monthly = (estimated_size_gb / 1024) * 5 * 0.1

                    return {
                        'start_date': start_date,
                        'end_date': end_date,
                        'total_records': total_records,
                        'unique_entities': unique_entities,
                        'days_of_data': days_of_data,
                        'estimated_minutes': round(estimated_minutes, 1),
                        'estimated_hours': round(estimated_hours, 2),
                        'estimated_size_gb': round(estimated_size_gb, 3),
                        'estimated_storage_cost': round(estimated_storage_cost, 4),
                        'estimated_query_cost_monthly': round(estimated_query_cost_monthly, 4),
                        'recommended_chunk_days': 7 if total_records > 100000 else 30
                    }

            except Exception as err:
                _LOGGER.error("Error estimating backfill: %s", err, exc_info=True)
                return None

        return await self.hass.async_add_executor_job(_estimate)