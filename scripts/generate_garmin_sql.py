#!/usr/bin/env python3
"""
Generate SQL INSERT statements for Garmin data backfill.

This script reads the Garmin CSV files and generates SQL that you can:
1. Review before executing
2. Run directly in BigQuery console
3. Easily rollback if needed (we have backups!)

No BigQuery credentials needed - just generates SQL.
"""

import csv
import json
import uuid
from datetime import datetime, timezone, time as dt_time
from pathlib import Path
from typing import Any, Dict, List, Optional


def safe_float(value: Any) -> Optional[float]:
    """Safely parse float."""
    if not value or value == "--":
        return None
    try:
        if isinstance(value, str):
            value = value.replace(",", "")
        return float(value)
    except (ValueError, TypeError):
        return None


def safe_int(value: Any) -> Optional[int]:
    """Safely parse int."""
    if not value or value == "--":
        return None
    try:
        if isinstance(value, str):
            value = value.replace(",", "")
        return int(value)
    except (ValueError, TypeError):
        return None


def parse_hrv_value(hrv_str: str) -> Optional[int]:
    """Parse HRV value string (e.g., '43ms') to integer."""
    if not hrv_str:
        return None
    try:
        return int(hrv_str.replace("ms", "").strip())
    except ValueError:
        return None


def sql_escape(value: Any) -> str:
    """Escape value for SQL."""
    if value is None:
        return "NULL"
    elif isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    elif isinstance(value, (int, float)):
        return str(value)
    elif isinstance(value, list):
        if not value:
            return "[]"
        # For REPEATED fields (labels)
        return "[]"
    else:
        # String - escape quotes and wrap
        value = str(value).replace("\\", "\\\\").replace("'", "\\'")
        return f"'{value}'"


def generate_hrv_inserts(csv_path: Path) -> List[str]:
    """Generate INSERT statements for HRV data."""
    inserts = []

    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)

        for row in reader:
            date_str = row["Date"]

            try:
                # Determine year from filename
                filename = csv_path.name
                if "Oct" in filename or "Nov" in filename:
                    year = 2025
                elif "Jul" in filename or "Aug" in filename or "Sep" in filename:
                    year = 2025
                else:
                    year = 2025

                # Parse date and set time to 6:00 AM UTC
                date_obj = datetime.strptime(f"{date_str} {year}", "%b %d %Y")
                timestamp = datetime.combine(date_obj.date(), dt_time(6, 0, 0))
                timestamp = timestamp.replace(tzinfo=timezone.utc).isoformat()

            except ValueError as e:
                print(f"Warning: Could not parse date '{date_str}': {e}")
                continue

            hrv_value = parse_hrv_value(row["Overnight HRV"])
            if hrv_value is None:
                continue

            # Parse baseline range
            baseline_str = row["Baseline"]
            baseline_min = None
            baseline_max = None
            if baseline_str and "-" in baseline_str:
                try:
                    parts = baseline_str.split("-")
                    baseline_min = int(parts[0].replace("ms", "").strip())
                    baseline_max = int(parts[1].replace("ms", "").strip())
                except (ValueError, IndexError):
                    pass

            seven_day_avg = parse_hrv_value(row["7d Avg"])

            # Generate unique IDs
            record_id = str(uuid.uuid4())
            context_id = str(uuid.uuid4())
            export_ts = datetime.now(timezone.utc).isoformat()

            # Create attributes JSON
            attributes = {
                "overnight_hrv_ms": hrv_value,
                "baseline_min_ms": baseline_min,
                "baseline_max_ms": baseline_max,
                "seven_day_avg_ms": seven_day_avg,
                "source": "garmin_csv_backfill",
                "device_class": "measurement",
            }
            attributes_json = json.dumps(attributes).replace("'", "\\'")

            # Parse timestamp for time features
            ts = datetime.fromisoformat(timestamp)
            hour = ts.hour
            month = ts.month

            # Build INSERT statement
            insert = f"""
INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '{record_id}', TIMESTAMP('{timestamp}'), 'state', 'sensor.hrv_status', 'sensor',
  '{hrv_value}', '{attributes_json}', TIMESTAMP('{timestamp}'),
  NULL, NULL, NULL,
  '{context_id}', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  {hour}, {ts.weekday()}, {ts.weekday() >= 5}, {hour < 6 or hour >= 22}, '{get_time_of_day(hour)}', {month}, '{get_season(month)}', TRUE,
  {hrv_value}, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('{export_ts}')
);"""

            inserts.append(insert)

    return inserts


def get_time_of_day(hour: int) -> str:
    """Get time of day category."""
    if 5 <= hour < 12:
        return "morning"
    elif 12 <= hour < 17:
        return "afternoon"
    elif 17 <= hour < 22:
        return "evening"
    else:
        return "night"


def get_season(month: int) -> str:
    """Get season from month."""
    if month in [12, 1, 2]:
        return "winter"
    elif month in [3, 4, 5]:
        return "spring"
    elif month in [6, 7, 8]:
        return "summer"
    else:
        return "autumn"


def main():
    """Generate SQL files."""
    print("=" * 70)
    print("Garmin Data SQL Generator")
    print("=" * 70)

    downloads_dir = Path.home() / "Downloads"
    output_dir = Path(__file__).parent / "generated_sql"
    output_dir.mkdir(exist_ok=True)

    # Process HRV files
    print("\n1. Processing HRV CSV files...")
    hrv_files = sorted(downloads_dir.glob("Garmin-HRV Status *.csv"))

    all_hrv_inserts = []
    for hrv_file in hrv_files:
        print(f"  Processing {hrv_file.name}...")
        inserts = generate_hrv_inserts(hrv_file)
        all_hrv_inserts.extend(inserts)
        print(f"  ✓ Generated {len(inserts)} INSERT statements")

    if all_hrv_inserts:
        output_file = output_dir / "backfill_hrv.sql"
        with open(output_file, "w") as f:
            f.write("-- Garmin HRV Data Backfill\n")
            f.write("-- Generated: " + datetime.now().isoformat() + "\n")
            f.write(f"-- Total records: {len(all_hrv_inserts)}\n")
            f.write("-- Source: Garmin CSV exports\n\n")
            f.write("-- BACKUP ALREADY CREATED: sensor_data_hrv_backup_20251110\n\n")
            f.write("\n".join(all_hrv_inserts))

        print(f"\n✓ Generated SQL file: {output_file}")
        print(f"  Total INSERT statements: {len(all_hrv_inserts)}")
        print(f"\nTo execute:")
        print(f"  1. Review the SQL file: {output_file}")
        print(f"  2. Copy and paste into BigQuery console")
        print(f"  3. Or use: bq query < {output_file}")
        print(f"\nTo rollback if needed:")
        print(f"  DELETE FROM `home-assistant-e8d2b.ha_data.sensor_data`")
        print(f"  WHERE entity_id = 'sensor.hrv_status'")
        print(f"  AND DATE(last_updated) >= '2025-07-15';")
        print(f"\n  Then restore from backup:")
        print(f"  INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data`")
        print(f"  SELECT * FROM `home-assistant-e8d2b.ha_data.sensor_data_hrv_backup_20251110`;")
    else:
        print("  WARNING: No HRV data found")

    print("\n" + "=" * 70)
    print("✓ SQL generation complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
