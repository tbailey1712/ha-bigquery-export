#!/usr/bin/env python3
"""
Backfill Garmin health data to BigQuery sensor_data table.

This script imports Garmin CSV exports and inserts them into the existing
Home Assistant BigQuery sensor_data table, making them appear as if they
came from the Garmin integration. This fills historical gaps.

Imports:
1. Activities → sensor.garmin_daily_* entities (daily summaries per activity type)
2. Sleep → Uses existing sensor.sleep_score format
3. HRV Status → sensor.hrv_status (fills gap from July-November)
"""

import csv
import json
import sys
import uuid
from datetime import datetime, timezone, time as dt_time, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

from google.cloud import bigquery
from google.oauth2 import service_account


# BigQuery configuration
PROJECT_ID = "home-assistant-e8d2b"
DATASET_ID = "ha_data"
TABLE_ID = "sensor_data"  # Use existing unified table


def init_bigquery_client():
    """Initialize BigQuery client using service account from Home Assistant config."""
    credentials_path = Path.home() / ".homeassistant" / "gcloud-key.json"

    if not credentials_path.exists():
        print(f"ERROR: Service account key not found at {credentials_path}")
        print("Please set GOOGLE_APPLICATION_CREDENTIALS environment variable or")
        print("place your service account key at ~/.homeassistant/gcloud-key.json")
        sys.exit(1)

    credentials = service_account.Credentials.from_service_account_file(
        str(credentials_path)
    )

    return bigquery.Client(credentials=credentials, project=PROJECT_ID)


def create_sensor_row(
    entity_id: str,
    state: str,
    attributes: Dict[str, Any],
    timestamp: datetime,
    domain: str = "sensor",
    friendly_name: Optional[str] = None,
    unit: Optional[str] = None,
    area_name: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Create a row in the unified timeline format matching the existing schema.

    This mimics what Home Assistant would create for a real sensor.
    """
    # Generate unique IDs
    record_id = str(uuid.uuid4())
    context_id = str(uuid.uuid4())

    # Current timestamp for export_timestamp
    export_ts = datetime.now(timezone.utc).isoformat()

    # Convert timestamp to ISO format
    timestamp_iso = timestamp.isoformat()

    row = {
        # Core identity
        "record_id": record_id,
        "timestamp": timestamp_iso,
        "record_type": "state",

        # Entity info
        "entity_id": entity_id,
        "domain": domain,

        # State-specific fields
        "state": state,
        "state_attributes": json.dumps(attributes),
        "last_updated": timestamp_iso,

        # Event-specific fields (NULL for states)
        "event_type": None,
        "event_data": None,
        "triggered_by": None,

        # Linking
        "context_id": context_id,
        "context_user_id": None,

        # Metadata
        "friendly_name": friendly_name or entity_id.replace("_", " ").title(),
        "unit_of_measurement": unit,
        "area_id": None,
        "area_name": area_name,
        "labels": [],

        # Time-based features (computed from timestamp)
        "hour_of_day": timestamp.hour,
        "day_of_week": timestamp.weekday(),
        "is_weekend": timestamp.weekday() >= 5,
        "is_night": timestamp.hour < 6 or timestamp.hour >= 22,
        "time_of_day": get_time_of_day(timestamp.hour),
        "month": timestamp.month,
        "season": get_season(timestamp.month),
        "state_changed": True,

        # Phase 1 features (will be computed based on state/attributes)
        "state_numeric": safe_float(state),
        "temperature_value": None,
        "humidity_value": None,
        "power_value": None,
        "energy_value": None,
        "room": None,
        "device_category": "fitness",  # All Garmin sensors are fitness-related
        "hvac_mode": None,
        "hvac_action": None,
        "target_temperature": None,
        "current_temperature": None,
        "fan_mode": None,

        "export_timestamp": export_ts,
    }

    return row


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


def safe_float(value: Any) -> Optional[float]:
    """Safely parse float, handling '--' and empty strings."""
    if not value or value == "--":
        return None
    try:
        if isinstance(value, str):
            value = value.replace(",", "")
        return float(value)
    except (ValueError, TypeError):
        return None


def safe_int(value: Any) -> Optional[int]:
    """Safely parse int, handling '--' and empty strings."""
    if not value or value == "--":
        return None
    try:
        if isinstance(value, str):
            value = value.replace(",", "")
        return int(value)
    except (ValueError, TypeError):
        return None


def parse_time_duration(time_str: str) -> Optional[int]:
    """Parse time duration string (HH:MM:SS or HH:MM:SS.s) to seconds."""
    if not time_str or time_str == "--":
        return None

    try:
        parts = time_str.split(":")
        hours = int(parts[0])
        minutes = int(parts[1])
        seconds = float(parts[2]) if len(parts) > 2 else 0
        return int(hours * 3600 + minutes * 60 + seconds)
    except (ValueError, IndexError):
        return None


def parse_hrv_value(hrv_str: str) -> Optional[int]:
    """Parse HRV value string (e.g., '43ms') to integer."""
    if not hrv_str:
        return None

    try:
        return int(hrv_str.replace("ms", "").strip())
    except ValueError:
        return None


def process_hrv_csv(csv_path: Path) -> List[Dict[str, Any]]:
    """
    Process HRV CSV and create sensor_data rows.

    Entity: sensor.hrv_status (matches existing entity)
    State: HRV value in milliseconds
    Attributes: baseline range, 7-day average
    """
    rows = []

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

                # Parse date and set time to 6:00 AM (typical wake-up time for overnight HRV)
                date_obj = datetime.strptime(f"{date_str} {year}", "%b %d %Y")
                timestamp = datetime.combine(date_obj.date(), dt_time(6, 0, 0))
                timestamp = timestamp.replace(tzinfo=timezone.utc)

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

            # Create attributes dict
            attributes = {
                "overnight_hrv_ms": hrv_value,
                "baseline_min_ms": baseline_min,
                "baseline_max_ms": baseline_max,
                "seven_day_avg_ms": seven_day_avg,
                "source": "garmin_csv_backfill",
                "device_class": "measurement",
            }

            # Create sensor row
            sensor_row = create_sensor_row(
                entity_id="sensor.hrv_status",
                state=str(hrv_value),
                attributes=attributes,
                timestamp=timestamp,
                friendly_name="HRV Status",
                unit="ms",
            )

            rows.append(sensor_row)

    return rows


def process_activities_csv(csv_path: Path) -> List[Dict[str, Any]]:
    """
    Process activities CSV and create daily summary sensors.

    Creates one entity per activity type with daily totals:
    - sensor.garmin_daily_running
    - sensor.garmin_daily_strength
    - sensor.garmin_daily_climbing
    etc.

    State: Number of activities that day
    Attributes: Total calories, distance, duration, etc.
    """
    rows = []

    # Group activities by date and type
    activities_by_date_type = {}

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            try:
                activity_date = datetime.strptime(row["Date"], "%Y-%m-%d %H:%M:%S")
                date_key = activity_date.date()
                activity_type = row["Activity Type"]

                key = (date_key, activity_type)
                if key not in activities_by_date_type:
                    activities_by_date_type[key] = []

                activities_by_date_type[key].append(row)

            except ValueError as e:
                print(f"Warning: Could not parse activity date: {e}")
                continue

    # Create daily summary sensors
    for (date_key, activity_type), activities in activities_by_date_type.items():
        # Create entity_id
        activity_slug = activity_type.lower().replace(" ", "_")
        entity_id = f"sensor.garmin_daily_{activity_slug}"

        # Set timestamp to noon on the activity date
        timestamp = datetime.combine(date_key, dt_time(12, 0, 0))
        timestamp = timestamp.replace(tzinfo=timezone.utc)

        # Aggregate metrics
        total_calories = sum(safe_int(a["Calories"]) or 0 for a in activities)
        total_duration = sum(parse_time_duration(a["Time"]) or 0 for a in activities)
        total_distance = sum(safe_float(a["Distance"]) or 0 for a in activities)

        avg_hr = None
        hr_values = [safe_int(a["Avg HR"]) for a in activities if safe_int(a["Avg HR"])]
        if hr_values:
            avg_hr = sum(hr_values) // len(hr_values)

        # Build attributes with all details
        attributes = {
            "activity_count": len(activities),
            "activity_type": activity_type,
            "total_calories": total_calories,
            "total_duration_seconds": total_duration,
            "total_duration_hours": round(total_duration / 3600, 2) if total_duration else 0,
            "total_distance_km": round(total_distance, 2) if total_distance else 0,
            "avg_heart_rate": avg_hr,
            "activities": [
                {
                    "time": a["Date"],
                    "title": a["Title"],
                    "calories": safe_int(a["Calories"]),
                    "duration": a["Time"],
                    "distance": a["Distance"],
                }
                for a in activities
            ],
            "source": "garmin_csv_backfill",
            "device_class": "measurement",
        }

        # State is the number of activities
        state = str(len(activities))

        # Create sensor row
        sensor_row = create_sensor_row(
            entity_id=entity_id,
            state=state,
            attributes=attributes,
            timestamp=timestamp,
            friendly_name=f"Garmin Daily {activity_type}",
            unit="activities",
        )

        rows.append(sensor_row)

    return rows


def check_existing_data(client: bigquery.Client, entity_id: str, start_date: str, end_date: str) -> int:
    """Check how many records already exist for this entity in the date range."""
    query = f"""
    SELECT COUNT(*) as count
    FROM `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}`
    WHERE entity_id = '{entity_id}'
    AND DATE(last_updated) BETWEEN '{start_date}' AND '{end_date}'
    """

    try:
        result = list(client.query(query).result())
        return result[0]["count"] if result else 0
    except Exception as e:
        print(f"Warning: Could not check existing data: {e}")
        return 0


def upload_to_bigquery(client: bigquery.Client, rows: List[Dict[str, Any]], dry_run: bool = False):
    """Upload rows to BigQuery sensor_data table."""
    if not rows:
        print("No rows to upload")
        return

    full_table_id = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"

    if dry_run:
        print(f"\nDRY RUN: Would upload {len(rows)} rows")
        print("\nSample row:")
        print(json.dumps(rows[0], indent=2, default=str))
        return

    print(f"Uploading {len(rows)} rows to {TABLE_ID}...")

    # Use streaming insert (matches existing integration behavior)
    errors = client.insert_rows_json(full_table_id, rows)

    if errors:
        print(f"ERROR: Encountered errors while uploading:")
        for error in errors:
            print(f"  {error}")
    else:
        print(f"✓ Successfully uploaded {len(rows)} rows")


def main():
    """Main backfill process."""
    import argparse

    parser = argparse.ArgumentParser(description="Backfill Garmin data to BigQuery")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be uploaded without actually uploading")
    args = parser.parse_args()

    print("=" * 70)
    print("Garmin Data Backfill to sensor_data Table")
    print("=" * 70)

    # Initialize BigQuery client
    print("\n1. Initializing BigQuery client...")
    client = init_bigquery_client()
    print("✓ Connected to BigQuery")

    # Process HRV data (PRIORITY: fills gap from July-November)
    print("\n2. Processing HRV data (fills gap from July-November)...")
    downloads_dir = Path.home() / "Downloads"
    hrv_files = sorted(downloads_dir.glob("Garmin-HRV Status *.csv"))

    all_hrv_rows = []
    for hrv_file in hrv_files:
        print(f"  Processing {hrv_file.name}...")
        hrv_rows = process_hrv_csv(hrv_file)
        all_hrv_rows.extend(hrv_rows)
        print(f"  ✓ Extracted {len(hrv_rows)} daily HRV readings")

    if all_hrv_rows:
        # Check what already exists
        if not args.dry_run:
            existing_count = check_existing_data(
                client, "sensor.hrv_status", "2025-07-01", "2025-11-30"
            )
            print(f"  Existing records in July-November: {existing_count}")

        print(f"\n  Total HRV records to upload: {len(all_hrv_rows)}")
        upload_to_bigquery(client, all_hrv_rows, dry_run=args.dry_run)
    else:
        print("  WARNING: No HRV files found")

    # Process activities
    print("\n3. Processing activities data...")
    activities_path = downloads_dir / "Garmin-Activities (1).csv"
    if activities_path.exists():
        activity_rows = process_activities_csv(activities_path)
        print(f"  ✓ Created {len(activity_rows)} daily activity summary records")
        upload_to_bigquery(client, activity_rows, dry_run=args.dry_run)
    else:
        print(f"  WARNING: Activities file not found at {activities_path}")

    print("\n" + "=" * 70)
    if args.dry_run:
        print("✓ Dry run complete! Review output above.")
        print("\nTo actually upload, run without --dry-run flag")
    else:
        print("✓ Backfill complete!")
    print("=" * 70)

    if not args.dry_run:
        print("\nYour Garmin data is now in the unified timeline:")
        print(f"  {PROJECT_ID}.{DATASET_ID}.{TABLE_ID}")
        print("\nQuery examples:")
        print("  -- Check HRV gap is filled")
        print("  SELECT DATE(last_updated) as date, state, state_attributes")
        print("  FROM `home-assistant-e8d2b.ha_data.sensor_data`")
        print("  WHERE entity_id = 'sensor.hrv_status'")
        print("  AND DATE(last_updated) BETWEEN '2025-07-01' AND '2025-11-30'")
        print("  ORDER BY date;")


if __name__ == "__main__":
    main()
