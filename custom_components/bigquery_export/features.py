"""Feature extraction functions for BigQuery Export.

These functions compute ML-ready features from entity states and attributes.
"""
from __future__ import annotations

import json
import logging
import math
from datetime import datetime
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import (
    area_registry as ar,
    entity_registry as er,
    label_registry as lr,
)

_LOGGER = logging.getLogger(__name__)


def safe_float(value: Any, default: float | None = None) -> float | None:
    """Safely convert value to float, return default if not possible."""
    if value is None:
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def extract_room_from_entity(entity_id: str, area_name: str | None = None) -> str | None:
    """Extract room name from entity_id or area_name."""
    if area_name:
        return area_name

    parts = entity_id.split('_')
    room_keywords = [
        'bedroom', 'bathroom', 'kitchen', 'basement', 'attic',
        'living', 'dining', 'family', 'office', 'garage', 'front',
    ]

    room_parts = []
    for i, part in enumerate(parts):
        if part.lower() in room_keywords:
            room_parts.append(part.title())
            if i + 1 < len(parts) and parts[i + 1].lower() in room_keywords:
                room_parts.append(parts[i + 1].title())
                break
            break

    return ' '.join(room_parts) if room_parts else None


def categorize_device(
    entity_id: str, domain: str, attributes: dict[str, Any]
) -> str:
    """Categorize device based on entity_id, domain, and attributes.

    Returns one of: temperature, humidity, power, energy, air_quality,
    hvac, motion, door_window, light, other.
    """
    device_class = attributes.get('device_class', '').lower()

    # Check device_class first (most reliable)
    category_map = {
        'temperature': 'temperature',
        'humidity': 'humidity',
        'power': 'power',
        'energy': 'energy',
        'motion': 'motion',
        'occupancy': 'motion',
        'door': 'door_window',
        'window': 'door_window',
        'opening': 'door_window',
    }
    if device_class in category_map:
        return category_map[device_class]

    # Check domain
    if domain == 'climate':
        return 'hvac'
    if domain == 'light':
        return 'light'

    # Check entity_id patterns
    entity_lower = entity_id.lower()
    if any(x in entity_lower for x in ['temperature', 'temp']):
        return 'temperature'
    if any(x in entity_lower for x in ['humidity', 'humid']):
        return 'humidity'
    if 'power' in entity_lower and 'power_factor' not in entity_lower:
        return 'power'
    if 'energy' in entity_lower:
        return 'energy'
    if any(x in entity_lower for x in ['co2', 'carbon_dioxide', 'voc', 'pm2', 'pm10', 'radon', 'air_quality']):
        return 'air_quality'
    if any(x in entity_lower for x in ['hvac', 'thermostat', 'climate', 'furnace', 'heat_pump']):
        return 'hvac'
    if any(x in entity_lower for x in ['motion', 'occupancy', 'presence']):
        return 'motion'
    if any(x in entity_lower for x in ['door', 'window']):
        return 'door_window'
    if any(x in entity_lower for x in ['light', 'lamp', 'bulb']):
        return 'light'

    return 'other'


def extract_domain_features(
    entity_id: str,
    state: str,
    attributes: dict[str, Any],
    domain: str,
    area_name: str | None = None,
) -> dict[str, Any]:
    """Extract all domain-specific features from entity state and attributes."""
    features = {
        "state_numeric": None,
        "temperature_value": None,
        "humidity_value": None,
        "power_value": None,
        "energy_value": None,
        "room": None,
        "device_category": None,
        "hvac_mode": None,
        "hvac_action": None,
        "target_temperature": None,
        "current_temperature": None,
        "fan_mode": None,
    }

    features["state_numeric"] = safe_float(state)
    features["room"] = extract_room_from_entity(entity_id, area_name)
    features["device_category"] = categorize_device(entity_id, domain, attributes)

    category = features["device_category"]
    state_num = features["state_numeric"]

    if category == 'temperature' and state_num is not None:
        features["temperature_value"] = state_num
    elif category == 'humidity' and state_num is not None:
        features["humidity_value"] = state_num
    elif category == 'power' and state_num is not None:
        features["power_value"] = state_num
    elif category == 'energy' and state_num is not None:
        features["energy_value"] = state_num
    elif category == 'hvac' or domain == 'climate':
        features["hvac_mode"] = attributes.get('hvac_mode') or (
            state if domain == 'climate' and state not in ['unavailable', 'unknown'] else None
        )
        features["hvac_action"] = attributes.get('hvac_action')
        features["target_temperature"] = safe_float(attributes.get('temperature'))
        features["current_temperature"] = safe_float(attributes.get('current_temperature'))
        features["fan_mode"] = attributes.get('fan_mode')
        if state_num is not None and features["current_temperature"] is None:
            features["current_temperature"] = state_num

    return features


def compute_time_features(
    timestamp: datetime, last_updated: datetime | None = None
) -> dict[str, Any]:
    """Compute time-based features for ML from a timestamp."""
    hour = timestamp.hour
    day_of_week = timestamp.weekday()
    month = timestamp.month

    if 6 <= hour < 12:
        time_of_day = "morning"
    elif 12 <= hour < 17:
        time_of_day = "afternoon"
    elif 17 <= hour < 21:
        time_of_day = "evening"
    else:
        time_of_day = "night"

    if month in (12, 1, 2):
        season = "winter"
    elif month in (3, 4, 5):
        season = "spring"
    elif month in (6, 7, 8):
        season = "summer"
    else:
        season = "fall"

    state_changed = True
    if last_updated:
        state_changed = abs((timestamp - last_updated).total_seconds()) > 1

    return {
        "hour_of_day": hour,
        "day_of_week": day_of_week,
        "is_weekend": day_of_week >= 5,
        "is_night": hour < 6 or hour >= 21,
        "time_of_day": time_of_day,
        "month": month,
        "season": season,
        "state_changed": state_changed,
    }


def encode_cyclic_time(timestamp: datetime) -> dict[str, float]:
    """Encode time cyclically using sin/cos for ML."""
    hour = timestamp.hour
    day_of_week = timestamp.weekday()

    hour_rad = 2 * math.pi * hour / 24
    day_rad = 2 * math.pi * day_of_week / 7

    return {
        "hour_sin": math.sin(hour_rad),
        "hour_cos": math.cos(hour_rad),
        "day_sin": math.sin(day_rad),
        "day_cos": math.cos(day_rad),
    }


def infer_occupancy(
    co2: float | None,
    motion_recently: bool,
    power: float | None,
    room: str | None,
) -> tuple[float | None, str | None]:
    """Infer occupancy probability from multiple signals."""
    signals = []
    weights = []

    if co2 is not None:
        if co2 > 800:
            signals.append(1.0)
            weights.append(0.5)
        elif co2 > 600:
            signals.append(0.7)
            weights.append(0.5)
        elif co2 < 450:
            signals.append(0.0)
            weights.append(0.5)
        else:
            signals.append(0.3)
            weights.append(0.3)

    if motion_recently:
        signals.append(1.0)
        weights.append(0.3)

    if power is not None and power > 50:
        signals.append(0.6)
        weights.append(0.2)

    if not signals:
        return None, None

    score = sum(s * w for s, w in zip(signals, weights)) / sum(weights)

    if len(signals) >= 2:
        confidence = "high"
    elif len(signals) == 1 and weights[0] >= 0.5:
        confidence = "medium"
    else:
        confidence = "low"

    return score, confidence


def prefetch_registries(hass: HomeAssistant) -> dict[str, Any]:
    """Pre-fetch HA registries on the event loop for thread-safe access.

    Must be called from the event loop thread. The returned dict can safely
    be passed to get_entity_metadata running in an executor thread.
    """
    from homeassistant.helpers import device_registry as dr

    return {
        "entity": er.async_get(hass),
        "area": ar.async_get(hass),
        "label": lr.async_get(hass),
        "device": dr.async_get(hass),
    }


def get_entity_metadata(
    hass: HomeAssistant,
    entity_id: str,
    registries: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Get entity metadata from registries (labels, areas).

    Falls back to parent device metadata if entity doesn't have explicit values.

    Args:
        hass: Home Assistant instance.
        entity_id: The entity ID to look up.
        registries: Optional pre-fetched registries from prefetch_registries().
            If provided, avoids calling async_get() from the executor thread.
    """
    metadata: dict[str, Any] = {
        "area_id": None,
        "area_name": None,
        "labels": [],
    }

    try:
        if registries:
            entity_registry = registries["entity"]
            area_registry = registries["area"]
            label_registry = registries["label"]
            device_registry = registries["device"]
        else:
            entity_registry = er.async_get(hass)
            area_registry = ar.async_get(hass)
            label_registry = lr.async_get(hass)
            from homeassistant.helpers import device_registry as dr
            device_registry = dr.async_get(hass)

        entity_entry = entity_registry.async_get(entity_id)

        if entity_entry:
            area_id = entity_entry.area_id

            if not area_id and entity_entry.device_id:
                device_entry = device_registry.async_get(entity_entry.device_id)
                if device_entry and device_entry.area_id:
                    area_id = device_entry.area_id

            if area_id:
                metadata["area_id"] = area_id
                area_entry = area_registry.areas.get(area_id)
                if area_entry:
                    metadata["area_name"] = area_entry.name

            label_ids = set(entity_entry.labels) if entity_entry.labels else set()

            if not label_ids and entity_entry.device_id:
                device_entry = device_registry.async_get(entity_entry.device_id)
                if device_entry and device_entry.labels:
                    label_ids = set(device_entry.labels)

            if label_ids:
                label_names = []
                for label_id in label_ids:
                    label_entry = label_registry.labels.get(label_id)
                    if label_entry and label_entry.name:
                        label_name = str(label_entry.name).strip()
                        if label_name:
                            label_names.append(label_name)
                metadata["labels"] = label_names

    except Exception as err:
        _LOGGER.debug("Could not get metadata for entity %s: %s", entity_id, err)

    return metadata
