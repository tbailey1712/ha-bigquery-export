#!/usr/bin/env python3
"""
HVAC Power Analysis - Automated Monthly Runner

This script runs the HVAC power analysis using BigQuery and generates a monthly report.

Usage:
    python scripts/run_hvac_analysis.py [--start-date YYYY-MM-DD] [--mode heating|cooling]

Requirements:
    pip install google-cloud-bigquery pandas tabulate

Environment:
    GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json

Output:
    - Prints statistical summary to console
    - Saves detailed CSV to reports/hvac_analysis_YYYY_MM.csv
    - Generates markdown report to reports/hvac_analysis_YYYY_MM.md
"""

import argparse
import os
import sys
from datetime import datetime, date, timedelta
from pathlib import Path
from typing import Dict, List, Tuple

try:
    from google.cloud import bigquery
    import pandas as pd
    from tabulate import tabulate
except ImportError as e:
    print(f"Error: Missing required package: {e}")
    print("Install with: pip install google-cloud-bigquery pandas tabulate")
    sys.exit(1)


PROJECT_ID = "home-assistant-e8d2b"
DATASET_ID = "ha_data"
TABLE_ID = "sensor_data"


def get_analysis_query(start_date: date, end_date: date, mode: str = "heating") -> str:
    """Generate the HVAC analysis query for the specified date range and mode."""

    hvac_state = "heating" if mode == "heating" else "cooling"

    # Adjust temperature buckets based on mode
    if mode == "heating":
        temp_buckets = """
        CASE
            WHEN ot.outdoor_temp_f < 20 THEN '<20°F'
            WHEN ot.outdoor_temp_f < 25 THEN '20-25°F'
            WHEN ot.outdoor_temp_f < 30 THEN '25-30°F'
            WHEN ot.outdoor_temp_f < 35 THEN '30-35°F'
            WHEN ot.outdoor_temp_f < 40 THEN '35-40°F'
            WHEN ot.outdoor_temp_f < 45 THEN '40-45°F'
            WHEN ot.outdoor_temp_f < 50 THEN '45-50°F'
            WHEN ot.outdoor_temp_f < 55 THEN '50-55°F'
            WHEN ot.outdoor_temp_f < 60 THEN '55-60°F'
            ELSE '60°F+'
        END as temp_range"""
        mode_detection = """
        CASE
            WHEN (epa.avg_eagle_after_w - epb.avg_eagle_before_w) < 600 THEN 'GAS'
            ELSE 'HEAT_PUMP'
        END as heating_mode"""
    else:  # cooling
        temp_buckets = """
        CASE
            WHEN ot.outdoor_temp_f < 65 THEN '<65°F'
            WHEN ot.outdoor_temp_f < 70 THEN '65-70°F'
            WHEN ot.outdoor_temp_f < 75 THEN '70-75°F'
            WHEN ot.outdoor_temp_f < 80 THEN '75-80°F'
            WHEN ot.outdoor_temp_f < 85 THEN '80-85°F'
            WHEN ot.outdoor_temp_f < 90 THEN '85-90°F'
            WHEN ot.outdoor_temp_f < 95 THEN '90-95°F'
            WHEN ot.outdoor_temp_f < 100 THEN '95-100°F'
            ELSE '100°F+'
        END as temp_range"""
        mode_detection = "'COOLING' as heating_mode"

    query = f"""
    WITH hvac_transitions AS (
        SELECT
            last_updated as transition_time,
            state as new_state,
            LAG(state) OVER (PARTITION BY entity_id ORDER BY last_updated) as prev_state,
            entity_id,
            TIMESTAMP_ADD(last_updated, INTERVAL -10 MINUTE) as power_before_start,
            TIMESTAMP_ADD(last_updated, INTERVAL -5 MINUTE) as power_before_end,
            TIMESTAMP_ADD(last_updated, INTERVAL 5 MINUTE) as power_after_start,
            TIMESTAMP_ADD(last_updated, INTERVAL 10 MINUTE) as power_after_end
        FROM `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}`
        WHERE entity_id IN ('sensor.upstairs_hvac_action', 'sensor.kitchen_hvac_action')
            AND DATE(last_updated) BETWEEN '{start_date}' AND '{end_date}'
    ),
    mode_starts AS (
        SELECT * FROM hvac_transitions
        WHERE prev_state IN ('idle', 'fan') AND new_state = '{hvac_state}'
    ),
    eagle_power_before AS (
        SELECT
            hs.entity_id,
            hs.transition_time,
            AVG(CAST(eagle.state AS FLOAT64) * 1000) as avg_eagle_before_w
        FROM mode_starts hs
        JOIN `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}` eagle
            ON eagle.entity_id = 'sensor.eagle3_meter_power_demand_kwh'
            AND eagle.last_updated BETWEEN hs.power_before_start AND hs.power_before_end
        GROUP BY hs.entity_id, hs.transition_time
    ),
    eagle_power_after AS (
        SELECT
            hs.entity_id,
            hs.transition_time,
            AVG(CAST(eagle.state AS FLOAT64) * 1000) as avg_eagle_after_w
        FROM mode_starts hs
        JOIN `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}` eagle
            ON eagle.entity_id = 'sensor.eagle3_meter_power_demand_kwh'
            AND eagle.last_updated BETWEEN hs.power_after_start AND hs.power_after_end
        GROUP BY hs.entity_id, hs.transition_time
    ),
    shelly_power_after AS (
        SELECT
            hs.entity_id,
            hs.transition_time,
            AVG(CAST(shelly.state AS FLOAT64)) as avg_shelly_after_w
        FROM mode_starts hs
        JOIN `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}` shelly
            ON (
                (hs.entity_id = 'sensor.upstairs_hvac_action' AND shelly.entity_id = 'sensor.shelly_attic_hvac_powercalc_power')
                OR (hs.entity_id = 'sensor.kitchen_hvac_action' AND shelly.entity_id = 'sensor.furnace_basement_power')
            )
            AND shelly.last_updated BETWEEN hs.power_after_start AND hs.power_after_end
        GROUP BY hs.entity_id, hs.transition_time
    ),
    outdoor_temp AS (
        SELECT
            hs.entity_id,
            hs.transition_time,
            AVG(CAST(temp.state AS FLOAT64)) as outdoor_temp_f
        FROM mode_starts hs
        JOIN `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}` temp
            ON (
                (hs.entity_id = 'sensor.upstairs_hvac_action' AND temp.entity_id = 'sensor.thermostat_upstairs_outdoor_temperature')
                OR (hs.entity_id = 'sensor.kitchen_hvac_action' AND temp.entity_id = 'sensor.thermostat_kitchen_outdoor_temperature')
            )
            AND temp.last_updated BETWEEN TIMESTAMP_ADD(hs.transition_time, INTERVAL -10 MINUTE)
                AND TIMESTAMP_ADD(hs.transition_time, INTERVAL 10 MINUTE)
        GROUP BY hs.entity_id, hs.transition_time
    ),
    power_analysis AS (
        SELECT
            hs.entity_id,
            hs.transition_time,
            ot.outdoor_temp_f,
            (epa.avg_eagle_after_w - epb.avg_eagle_before_w) as eagle_delta_w,
            spa.avg_shelly_after_w as shelly_indoor_w,
            (epa.avg_eagle_after_w - epb.avg_eagle_before_w - spa.avg_shelly_after_w) as outdoor_hp_w,
            {mode_detection},
            {temp_buckets}
        FROM mode_starts hs
        JOIN eagle_power_before epb ON hs.entity_id = epb.entity_id AND hs.transition_time = epb.transition_time
        JOIN eagle_power_after epa ON hs.entity_id = epa.entity_id AND hs.transition_time = epa.transition_time
        LEFT JOIN shelly_power_after spa ON hs.entity_id = spa.entity_id AND hs.transition_time = spa.transition_time
        JOIN outdoor_temp ot ON hs.entity_id = ot.entity_id AND hs.transition_time = ot.transition_time
        WHERE (epa.avg_eagle_after_w - epb.avg_eagle_before_w) BETWEEN 50 AND 8000
            AND epb.avg_eagle_before_w > 0
            AND epa.avg_eagle_after_w > 0
            AND ot.outdoor_temp_f IS NOT NULL
            AND spa.avg_shelly_after_w IS NOT NULL
    )
    SELECT
        entity_id,
        heating_mode,
        temp_range,
        COUNT(*) as sample_count,
        ROUND(MIN(outdoor_hp_w), 0) as min_outdoor_hp_w,
        ROUND(APPROX_QUANTILES(outdoor_hp_w, 100)[OFFSET(25)], 0) as p25_outdoor_hp_w,
        ROUND(APPROX_QUANTILES(outdoor_hp_w, 100)[OFFSET(50)], 0) as median_outdoor_hp_w,
        ROUND(APPROX_QUANTILES(outdoor_hp_w, 100)[OFFSET(75)], 0) as p75_outdoor_hp_w,
        ROUND(MAX(outdoor_hp_w), 0) as max_outdoor_hp_w,
        ROUND(AVG(outdoor_hp_w), 0) as avg_outdoor_hp_w,
        ROUND(AVG(shelly_indoor_w), 0) as avg_indoor_w,
        ROUND(AVG(eagle_delta_w), 0) as avg_total_delta_w,
        ROUND(MIN(outdoor_temp_f), 1) as min_temp_f,
        ROUND(MAX(outdoor_temp_f), 1) as max_temp_f
    FROM power_analysis
    GROUP BY entity_id, heating_mode, temp_range
    ORDER BY entity_id, heating_mode, min_temp_f
    """

    return query


def run_analysis(start_date: date, end_date: date, mode: str = "heating") -> pd.DataFrame:
    """Run the HVAC analysis query and return results as a DataFrame."""

    client = bigquery.Client(project=PROJECT_ID)
    query = get_analysis_query(start_date, end_date, mode)

    print(f"Running {mode} mode analysis for {start_date} to {end_date}...")
    print("This may take 30-60 seconds...\n")

    df = client.query(query).to_dataframe()

    return df


def generate_markdown_report(df: pd.DataFrame, start_date: date, end_date: date, mode: str) -> str:
    """Generate a markdown report from the analysis results."""

    report = f"""# HVAC Power Analysis Report
## {mode.title()} Mode - {start_date} to {end_date}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Data Period:** {start_date} to {end_date} ({(end_date - start_date).days} days)
**Mode:** {mode.upper()}
**Total Transitions Analyzed:** {df['sample_count'].sum()}

---

## Summary by Zone and Temperature

### Kitchen/Basement HVAC

"""

    # Kitchen data
    kitchen_df = df[df['entity_id'] == 'sensor.kitchen_hvac_action'].copy()
    if not kitchen_df.empty:
        report += "| Temp Range | Mode | Samples | Median Outdoor HP (W) | Avg Indoor (W) | Total (W) |\n"
        report += "|------------|------|---------|----------------------|----------------|----------|\n"
        for _, row in kitchen_df.iterrows():
            total = row['median_outdoor_hp_w'] + row['avg_indoor_w']
            report += f"| {row['temp_range']} | {row['heating_mode']} | {row['sample_count']} | "
            report += f"{row['median_outdoor_hp_w']:.0f} | {row['avg_indoor_w']:.0f} | {total:.0f} |\n"
    else:
        report += "*No data available for this period*\n"

    report += "\n### Upstairs/Attic HVAC\n\n"

    # Upstairs data
    upstairs_df = df[df['entity_id'] == 'sensor.upstairs_hvac_action'].copy()
    if not upstairs_df.empty:
        report += "| Temp Range | Mode | Samples | Median Outdoor HP (W) | Avg Indoor (W) | Total (W) |\n"
        report += "|------------|------|---------|----------------------|----------------|----------|\n"
        for _, row in upstairs_df.iterrows():
            total = row['median_outdoor_hp_w'] + row['avg_indoor_w']
            report += f"| {row['temp_range']} | {row['heating_mode']} | {row['sample_count']} | "
            report += f"{row['median_outdoor_hp_w']:.0f} | {row['avg_indoor_w']:.0f} | {total:.0f} |\n"
    else:
        report += "*No data available for this period*\n"

    # Analysis notes
    report += "\n---\n\n## Analysis Notes\n\n"

    # Check for gas switchover (heating mode only)
    if mode == "heating":
        gas_temps = df[df['heating_mode'] == 'GAS']['max_temp_f']
        hp_temps = df[df['heating_mode'] == 'HEAT_PUMP']['min_temp_f']

        if not gas_temps.empty and not hp_temps.empty:
            gas_max = gas_temps.max()
            hp_min = hp_temps.min()
            report += f"**Gas Forced Air Switchover:** Detected between {gas_max:.1f}°F and {hp_min:.1f}°F\n\n"
        elif not gas_temps.empty:
            report += f"**Gas Forced Air:** Active up to {gas_temps.max():.1f}°F (no heat pump data for comparison)\n\n"
        elif not hp_temps.empty:
            report += f"**Heat Pump:** Active down to {hp_temps.min():.1f}°F (no gas mode detected)\n\n"

    # Sample count warnings
    low_sample_rows = df[df['sample_count'] < 5]
    if not low_sample_rows.empty:
        report += "**⚠️ Low Sample Count Warning:**\n\n"
        report += "The following temperature ranges have fewer than 5 samples. "
        report += "Estimates may be unreliable. Wait for more data before updating configuration.\n\n"
        for _, row in low_sample_rows.iterrows():
            zone = "Kitchen" if "kitchen" in row['entity_id'] else "Upstairs"
            report += f"- {zone}: {row['temp_range']} ({row['sample_count']} samples)\n"
        report += "\n"

    # Temperature coverage
    report += "**Temperature Coverage:**\n\n"
    report += f"- Minimum: {df['min_temp_f'].min():.1f}°F\n"
    report += f"- Maximum: {df['max_temp_f'].max():.1f}°F\n"
    report += f"- Unique ranges: {df['temp_range'].nunique()}\n\n"

    # Recommended actions
    report += "---\n\n## Recommended Actions\n\n"

    if df['sample_count'].sum() < 20:
        report += "1. **Continue collecting data** - Less than 20 transitions analyzed. "
        report += "Run this analysis again next month.\n"
    else:
        report += "1. **Sufficient data collected** - Ready to update power estimates.\n"

    sufficient_data = df[df['sample_count'] >= 5]
    if not sufficient_data.empty:
        report += "2. **Update YAML configuration** with the following estimates:\n\n"
        report += "```yaml\n"

        # Kitchen estimates
        kitchen_sufficient = sufficient_data[sufficient_data['entity_id'] == 'sensor.kitchen_hvac_action']
        if not kitchen_sufficient.empty:
            report += "# Kitchen outdoor heat pump estimates:\n"
            for _, row in kitchen_sufficient.iterrows():
                temp_lower = row['min_temp_f']
                temp_upper = temp_lower + 5
                report += f"{{% elif outdoor_temp < {temp_upper:.0f} %}}  # {row['temp_range']}\n"
                report += f"  {row['median_outdoor_hp_w']:.0f}  # Based on {row['sample_count']} samples\n"

        # Upstairs estimates
        upstairs_sufficient = sufficient_data[sufficient_data['entity_id'] == 'sensor.upstairs_hvac_action']
        if not upstairs_sufficient.empty:
            report += "\n# Upstairs outdoor heat pump estimates:\n"
            for _, row in upstairs_sufficient.iterrows():
                temp_lower = row['min_temp_f']
                temp_upper = temp_lower + 5
                report += f"{{% elif outdoor_temp < {temp_upper:.0f} %}}  # {row['temp_range']}\n"
                report += f"  {row['median_outdoor_hp_w']:.0f}  # Based on {row['sample_count']} samples\n"

        report += "```\n\n"

    report += "\n---\n\n"
    report += "**Next Analysis:** Run again in 30 days to capture new temperature ranges.\n"
    report += f"**Command:** `python scripts/run_hvac_analysis.py --start-date {end_date + timedelta(days=1)}`\n"

    return report


def main():
    parser = argparse.ArgumentParser(description="Run HVAC power analysis")
    parser.add_argument(
        '--start-date',
        type=str,
        default=(date.today() - timedelta(days=90)).strftime('%Y-%m-%d'),
        help='Analysis start date (YYYY-MM-DD), default: 90 days ago'
    )
    parser.add_argument(
        '--end-date',
        type=str,
        default=date.today().strftime('%Y-%m-%d'),
        help='Analysis end date (YYYY-MM-DD), default: today'
    )
    parser.add_argument(
        '--mode',
        type=str,
        choices=['heating', 'cooling'],
        default='heating',
        help='HVAC mode to analyze (heating or cooling)'
    )
    parser.add_argument(
        '--output-dir',
        type=str,
        default='reports',
        help='Output directory for reports'
    )

    args = parser.parse_args()

    # Parse dates
    start_date = date.fromisoformat(args.start_date)
    end_date = date.fromisoformat(args.end_date)

    # Validate dates
    if start_date >= end_date:
        print("Error: start-date must be before end-date")
        sys.exit(1)

    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(exist_ok=True)

    # Run analysis
    try:
        df = run_analysis(start_date, end_date, args.mode)
    except Exception as e:
        print(f"Error running analysis: {e}")
        sys.exit(1)

    # Display results
    if df.empty:
        print("No data found for the specified period.")
        print("Try a different date range or check that sensors are collecting data.")
        sys.exit(1)

    print("Analysis Results:")
    print("=" * 80)
    print(tabulate(df, headers='keys', tablefmt='grid', showindex=False))
    print()

    # Save CSV
    csv_filename = f"hvac_analysis_{args.mode}_{end_date.strftime('%Y_%m')}.csv"
    csv_path = output_dir / csv_filename
    df.to_csv(csv_path, index=False)
    print(f"✓ Detailed results saved to: {csv_path}")

    # Generate and save markdown report
    report = generate_markdown_report(df, start_date, end_date, args.mode)
    md_filename = f"hvac_analysis_{args.mode}_{end_date.strftime('%Y_%m')}.md"
    md_path = output_dir / md_filename
    with open(md_path, 'w') as f:
        f.write(report)
    print(f"✓ Report saved to: {md_path}")
    print()

    # Print summary
    print("Summary:")
    print(f"  Total transitions: {df['sample_count'].sum()}")
    print(f"  Temperature range: {df['min_temp_f'].min():.1f}°F to {df['max_temp_f'].max():.1f}°F")
    print(f"  Zones analyzed: {df['entity_id'].nunique()}")

    if args.mode == "heating":
        gas_count = df[df['heating_mode'] == 'GAS']['sample_count'].sum()
        hp_count = df[df['heating_mode'] == 'HEAT_PUMP']['sample_count'].sum()
        print(f"  Gas mode transitions: {gas_count}")
        print(f"  Heat pump transitions: {hp_count}")


if __name__ == '__main__':
    main()
