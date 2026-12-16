"""Entity and attribute filter settings: parsing, repair and the optional filters file.

Pure functions with no Home Assistant imports, so the options form, the
filters file and the export path all share one definition of the rules.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from .const import (
    CONF_ALLOWED_ENTITIES,
    CONF_DENIED_ATTRIBUTES,
    CONF_DENIED_ATTRIBUTES_EXCEPT,
    CONF_FILTERING_MODE,
    FILTERING_MODE_EXCLUDE,
    FILTERING_MODE_INCLUDE,
)

_SEPARATORS = re.compile(r"[\n,;]")

FILE_KEY_EXCLUDE = "exclude_entities"
FILE_KEY_INCLUDE = "include_entities"
FILE_KEY_DENY = "deny_attributes"
FILE_KEY_DENY_EXCEPT = "deny_attributes_except"
_FILE_KEYS = {FILE_KEY_EXCLUDE, FILE_KEY_INCLUDE, FILE_KEY_DENY, FILE_KEY_DENY_EXCEPT}


class FiltersFileError(ValueError):
    """The filters file is missing or its content is not usable."""


@dataclass(frozen=True)
class FilterConfig:
    """Effective filter settings for an export."""

    mode: str = FILTERING_MODE_EXCLUDE
    entity_patterns: list[str] = field(default_factory=list)
    denied_attributes: dict[str, list[str]] = field(default_factory=dict)
    denied_attributes_except: list[str] = field(default_factory=list)


def _items(text: str) -> list[str]:
    return [item.strip() for item in _SEPARATORS.split(text or "") if item.strip()]


def parse_pattern_list(text: str) -> list[str]:
    """Split text on newlines, commas and semicolons into unique patterns, in order."""
    return list(dict.fromkeys(_items(text)))


def parse_denied_attributes(text: str) -> dict[str, list[str]]:
    """Parse 'pattern:attribute' items separated by newlines, commas or semicolons.

    An item without a colon is another attribute for the previous pattern, so
    'device_tracker.*: latitude, longitude' denies both.
    """
    denied: dict[str, list[str]] = {}
    pattern: str | None = None
    for item in _items(text):
        if ":" in item:
            pattern, attr = (part.strip() for part in item.split(":", 1))
        else:
            attr = item
        if not pattern or not attr:
            continue
        attrs = denied.setdefault(pattern, [])
        if attr not in attrs:
            attrs.append(attr)
    return denied


def format_denied_attributes(denied: dict[str, Any]) -> str:
    """Render denied attributes as one 'pattern:attribute' per line for the form."""
    lines = []
    for pattern, attrs in (denied or {}).items():
        for attr in attrs if isinstance(attrs, list) else [attrs]:
            lines.append(f"{pattern}:{attr}")
    return "\n".join(lines)


def repair_denied_attributes(stored: dict[str, Any]) -> tuple[dict[str, list[str]], bool]:
    """Re-parse a stored value whose entries were collapsed by a single-line form.

    Returns the normalized mapping and whether it differs from what was stored.
    """
    repaired = parse_denied_attributes(format_denied_attributes(stored))
    return repaired, repaired != stored


def repaired_options(options: dict[str, Any]) -> dict[str, Any] | None:
    """Return options with collapsed denied attributes repaired, or None if they are fine."""
    stored = options.get(CONF_DENIED_ATTRIBUTES)
    if not stored:
        return None
    repaired, changed = repair_denied_attributes(stored)
    if not changed:
        return None
    return {**options, CONF_DENIED_ATTRIBUTES: repaired}


def filters_from_options(options: dict[str, Any]) -> FilterConfig:
    """Build the filter settings held in a config entry's options."""
    return FilterConfig(
        mode=options.get(CONF_FILTERING_MODE, FILTERING_MODE_EXCLUDE),
        entity_patterns=list(options.get(CONF_ALLOWED_ENTITIES) or []),
        denied_attributes=dict(options.get(CONF_DENIED_ATTRIBUTES) or {}),
        denied_attributes_except=list(options.get(CONF_DENIED_ATTRIBUTES_EXCEPT) or []),
    )


def resolve_filters_path(config_dir: str, name: str) -> Path:
    """Resolve a filters file name against the HA config directory.

    The file must live inside the config directory.
    """
    base = Path(config_dir).resolve()
    path = (base / name.strip()).resolve()
    if path != base and base not in path.parents:
        raise FiltersFileError(f"Filters file must be inside the config directory: {name}")
    return path


def _string_list(data: dict, key: str) -> list[str]:
    value = data.get(key) or []
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise FiltersFileError(f"{key} must be a list of strings")
    return list(dict.fromkeys(v.strip() for v in value if v.strip()))


def load_filters_file(path: str | Path) -> FilterConfig:
    """Read filter settings from a YAML file. Blocking; call from an executor."""
    path = Path(path)
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError as err:
        raise FiltersFileError(f"Filters file not found: {path}") from err
    except OSError as err:
        raise FiltersFileError(f"Cannot read filters file {path}: {err}") from err
    except yaml.YAMLError as err:
        raise FiltersFileError(f"Invalid YAML in filters file {path}: {err}") from err

    if data is None:
        data = {}
    if not isinstance(data, dict):
        raise FiltersFileError(f"Filters file {path} must be a mapping of settings")
    unknown = sorted(set(data) - _FILE_KEYS)
    if unknown:
        raise FiltersFileError(
            f"Unknown keys in filters file {path}: {', '.join(map(str, unknown))}"
        )
    if data.get(FILE_KEY_EXCLUDE) and data.get(FILE_KEY_INCLUDE):
        raise FiltersFileError(
            f"Filters file {path} sets both {FILE_KEY_EXCLUDE} and {FILE_KEY_INCLUDE}; use one"
        )

    deny_raw = data.get(FILE_KEY_DENY) or {}
    if not isinstance(deny_raw, dict):
        raise FiltersFileError(f"{FILE_KEY_DENY} must map entity patterns to attribute lists")
    denied: dict[str, list[str]] = {}
    for pattern, attrs in deny_raw.items():
        if isinstance(attrs, str):
            attrs = [attrs]
        if not isinstance(attrs, list) or not all(isinstance(a, str) for a in attrs):
            raise FiltersFileError(
                f"{FILE_KEY_DENY}: attributes for {pattern!r} must be a string or a list of strings"
            )
        denied[str(pattern).strip()] = list(dict.fromkeys(a.strip() for a in attrs if a.strip()))

    if data.get(FILE_KEY_INCLUDE):
        mode, patterns = FILTERING_MODE_INCLUDE, _string_list(data, FILE_KEY_INCLUDE)
    else:
        mode, patterns = FILTERING_MODE_EXCLUDE, _string_list(data, FILE_KEY_EXCLUDE)
    return FilterConfig(mode, patterns, denied, _string_list(data, FILE_KEY_DENY_EXCEPT))
