"""Sensors for how much data is in BigQuery, how it grows and what it costs."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.entity import DeviceInfo

from .const import DOMAIN
from .storage_stats import GIB

Stats = dict[str, Any]


def _gib(value: int | None, digits: int = 2) -> float | None:
    return None if value is None else round(value / GIB, digits)


def _pick(*keys: str) -> Callable[[Stats], dict[str, Any]]:
    return lambda stats: {key: stats.get(key) for key in keys}


def _size_attributes(stats: Stats) -> dict[str, Any]:
    return {
        "physical_gib": _gib(stats.get("physical_bytes")),
        "active_logical_gib": _gib(stats.get("active_logical_bytes")),
        "long_term_logical_gib": _gib(stats.get("long_term_logical_bytes")),
        "compression_ratio": stats.get("compression_ratio"),
        "billing_model": stats.get("billing_model"),
        "tables": [
            {
                "name": table["name"],
                "rows": table["rows"],
                "logical_gib": _gib(table["logical_bytes"]),
                "physical_gib": _gib(table["physical_bytes"]),
            }
            for table in (stats.get("tables") or [])[:15]
        ],
    }


def _growth_attributes(stats: Stats) -> dict[str, Any]:
    return {
        "gib_per_day": _gib(stats.get("bytes_per_day"), 3),
        "projected_gib_30_days": _gib(stats.get("projected_bytes_30_days")),
        "rows_per_day": stats.get("rows_per_day"),
        "rows_last_7_days": stats.get("rows_last_7_days"),
        "rows_previous_7_days": stats.get("rows_previous_7_days"),
        "row_growth_pct": stats.get("row_growth_pct"),
    }


def _richness_attributes(stats: Stats) -> dict[str, Any]:
    return {
        "day": stats.get("richness_day"),
        "rows": stats.get("richness_rows"),
        "attribute_rows_pct": stats.get("attribute_rows_pct"),
        "attribute_only_rows_pct": stats.get("attribute_only_rows_pct"),
        "avg_attribute_keys": stats.get("avg_attribute_keys"),
        "avg_attribute_bytes": stats.get("avg_attribute_bytes"),
        "entities": stats.get("entities"),
    }


def _free_storage_attributes(stats: Stats) -> dict[str, Any]:
    physical = stats.get("billing_model") == "PHYSICAL"
    return {
        "billing_model": stats.get("billing_model"),
        "billed_gib": _gib(stats.get("physical_bytes" if physical else "logical_bytes")),
        "free_gib": (stats.get("pricing") or {}).get("free_storage_gib"),
    }


def _free_query_attributes(stats: Stats) -> dict[str, Any]:
    attrs = {
        "billed_gib": _gib(stats.get("query_bytes_billed")),
        "projected_pct": stats.get("free_query_projected_pct"),
        "jobs": stats.get("query_jobs"),
        "free_tib": (stats.get("pricing") or {}).get("free_query_tib"),
        "scope": "all queries in the project this month",
    }
    error = (stats.get("errors") or {}).get("query_usage")
    if error:
        attrs["error"] = error
    return attrs


@dataclass(frozen=True)
class StorageSensorDescription:
    """One storage sensor: where its value and attributes come from."""

    key: str
    name: str
    icon: str
    value: Callable[[Stats], Any]
    attributes: Callable[[Stats], dict[str, Any]]
    unit: str | None = None
    measurement: bool = True


STORAGE_SENSORS: tuple[StorageSensorDescription, ...] = (
    StorageSensorDescription(
        key="storage_history",
        name="BigQuery History",
        icon="mdi:calendar-range",
        unit="weeks",
        value=lambda s: s.get("weeks_of_data"),
        attributes=_pick("oldest_date", "newest_date", "days_with_data", "missing_days"),
    ),
    StorageSensorDescription(
        key="storage_rows",
        name="BigQuery Rows",
        icon="mdi:table-large",
        unit="rows",
        value=lambda s: s.get("total_rows"),
        attributes=_pick(
            "rows_per_day", "rows_last_7_days", "rows_previous_7_days", "row_growth_pct"
        ),
    ),
    StorageSensorDescription(
        key="storage_size",
        name="BigQuery Storage",
        icon="mdi:database",
        unit="GiB",
        value=lambda s: _gib(s.get("logical_bytes")),
        attributes=_size_attributes,
    ),
    StorageSensorDescription(
        key="storage_growth",
        name="BigQuery Storage Growth",
        icon="mdi:trending-up",
        unit="GiB/week",
        value=lambda s: _gib(s.get("bytes_last_7_days"), 3),
        attributes=_growth_attributes,
    ),
    StorageSensorDescription(
        key="attribute_richness",
        name="Attribute Richness",
        icon="mdi:code-json",
        unit="attributes/row",
        value=lambda s: s.get("avg_attribute_keys"),
        attributes=_richness_attributes,
    ),
    StorageSensorDescription(
        key="free_storage",
        name="BigQuery Free Storage Used",
        icon="mdi:gauge",
        unit="%",
        value=lambda s: s.get("free_storage_used_pct"),
        attributes=_free_storage_attributes,
    ),
    StorageSensorDescription(
        key="free_query",
        name="BigQuery Free Query Used",
        icon="mdi:gauge",
        unit="%",
        value=lambda s: s.get("free_query_used_pct"),
        attributes=_free_query_attributes,
    ),
    StorageSensorDescription(
        key="monthly_cost",
        name="BigQuery Monthly Cost",
        icon="mdi:currency-usd",
        unit="USD",
        value=lambda s: s.get("monthly_cost"),
        attributes=_pick(
            "storage_cost",
            "billing_model",
            "storage_cost_logical",
            "storage_cost_physical",
            "cheaper_billing_model",
            "billing_model_saving",
            "query_cost",
            "query_cost_projected",
            "pricing",
        ),
    ),
)


class StorageStatSensor(SensorEntity):
    """A storage statistic, refreshed once a day from BigQuery metadata."""

    _attr_should_poll = False
    _attr_has_entity_name = True

    def __init__(
        self,
        config_entry: ConfigEntry,
        description: StorageSensorDescription,
        version: str = "0.0.0",
    ) -> None:
        """Initialize the sensor."""
        self.key = description.key
        self._description = description
        self._stats: Stats | None = None
        self._attr_name = description.name
        self._attr_unique_id = f"{config_entry.entry_id}_{description.key}"
        self._attr_icon = description.icon
        self._attr_native_unit_of_measurement = description.unit
        if description.measurement:
            self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, config_entry.entry_id)},
            name="BigQuery Export",
            manufacturer="Custom",
            model="Data Export Service",
            sw_version=version,
        )

    @property
    def native_value(self) -> Any:
        """Return the headline number."""
        return self._description.value(self._stats) if self._stats else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the supporting numbers."""
        if not self._stats:
            return {}
        attrs = self._description.attributes(self._stats)
        attrs["updated"] = self._stats.get("updated")
        return attrs

    def set_stats(self, stats: Stats) -> None:
        """Store new statistics without writing state (for use before the entity is added)."""
        self._stats = stats

    async def async_update_data(self, stats: Stats) -> None:
        """Store new statistics and publish them."""
        self._stats = stats
        self.async_schedule_update_ha_state()


def build_storage_sensors(
    config_entry: ConfigEntry, version: str = "0.0.0"
) -> list[StorageStatSensor]:
    """Create the full storage sensor set."""
    return [StorageStatSensor(config_entry, d, version) for d in STORAGE_SENSORS]
