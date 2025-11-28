# HVAC Analysis Scripts

This directory contains reusable scripts for monthly HVAC power analysis.

## Quick Start

### Prerequisites

```bash
# Install Python dependencies
pip install google-cloud-bigquery pandas tabulate

# Set up Google Cloud authentication
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account-key.json"
```

### Run Monthly Analysis

```bash
# Heating mode (Oct-Apr)
python run_hvac_analysis.py --mode heating

# Cooling mode (May-Sep)
python run_hvac_analysis.py --mode cooling
```

### Output

- Console display with statistical summary
- `../reports/hvac_analysis_{mode}_YYYY_MM.csv` - Detailed data
- `../reports/hvac_analysis_{mode}_YYYY_MM.md` - Analysis report

## Files

- **`analyze_hvac_power.sql`** - Raw SQL query for BigQuery console
- **`run_hvac_analysis.py`** - Automated Python script (recommended)
- **`README.md`** - This file

## Documentation

See [`HVAC_ANALYSIS_METHODOLOGY.md`](../HVAC_ANALYSIS_METHODOLOGY.md) for:
- Seasonal analysis schedule
- How to interpret results
- When to update configuration
- Troubleshooting guide

## Usage Examples

```bash
# Default: Last 90 days, heating mode
python run_hvac_analysis.py

# Custom date range
python run_hvac_analysis.py \
  --start-date 2025-12-01 \
  --end-date 2025-12-31 \
  --mode heating

# Cooling mode for summer
python run_hvac_analysis.py \
  --start-date 2026-06-01 \
  --end-date 2026-08-31 \
  --mode cooling

# Custom output directory
python run_hvac_analysis.py --output-dir ../custom_reports
```

## Monthly Schedule

**First week of each month:**
1. Run analysis for previous month's data
2. Review generated report in `reports/`
3. Check for temperature ranges with ≥5 samples
4. Update YAML configuration if needed
5. Document changes in CHANGELOG

**Seasonal focus:**
- **Winter (Dec-Feb):** Capture <30°F gas mode data
- **Spring (Mar-May):** Transition data, 45-65°F
- **Summer (Jun-Aug):** Cooling mode, 75-95°F
- **Fall (Sep-Nov):** Transition data, 40-60°F

## Troubleshooting

**"No module named 'google.cloud'"**
```bash
pip install google-cloud-bigquery
```

**"Authentication error"**
```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/key.json"
# Or: gcloud auth application-default login
```

**"No data found"**
- Check date range includes HVAC activity
- Verify sensors are collecting data
- Try expanding date range (--start-date further in past)

## Support

For issues or questions, see:
- Main methodology: `../HVAC_ANALYSIS_METHODOLOGY.md`
- Latest analysis: `../HVAC_POWER_ANALYSIS_V2_NOV2025.md`
- Configuration: `../hvac_power_estimates_v4_real_data.yaml`
