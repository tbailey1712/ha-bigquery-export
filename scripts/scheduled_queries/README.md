# BigQuery Scheduled Queries Setup Guide

## Overview

Automated weekly and monthly aggregation queries that populate summary tables for fast reporting and AI insights generation.

**Tables:**
- `weekly_home_summary` - Updated every Monday at 6 AM
- `monthly_home_summary` - Updated 1st of each month at 6 AM

**Benefits:**
- ✅ Pre-aggregated data = instant report generation
- ✅ Reduces query costs (no scanning full dataset each time)
- ✅ Enables week-over-week and year-over-year trends
- ✅ Automated - no manual intervention required

**Cost:** ~$0.36/month ($0.01/week + $0.02/month × 12 months)

---

## Setup Method 1: BigQuery Console (Recommended)

### Weekly Summary Query

1. **Navigate to Scheduled Queries:**
   - Go to [BigQuery Console](https://console.cloud.google.com/bigquery?project=home-assistant-e8d2b)
   - Click **"Scheduled queries"** in the left navigation
   - Click **"CREATE SCHEDULED QUERY"** button

2. **Configure Query:**
   - **Query name:** `Weekly Home Summary Refresh`
   - **SQL:** Copy and paste contents of `weekly_summary_refresh.sql`
   - **Schedule:**
     - Repeats: `Weekly`
     - Day: `Monday`
     - Time: `06:00` (Pacific Time)
   - **Destination:**
     - Dataset: `ha_data`
     - Table: Leave blank (query handles INSERT directly)
     - Write preference: `Append to table`
   - **Advanced options:**
     - Location: `US (multi-region)`
     - Enable email notifications on failure: ✅

3. **Save and Enable:**
   - Click **"Save"**
   - Verify status shows "Enabled"

### Monthly Summary Query

Follow same steps but use:
- **Query name:** `Monthly Home Summary Refresh`
- **SQL:** Copy from `monthly_summary_refresh.sql`
- **Schedule:**
  - Repeats: `Monthly`
  - Day: `1` (first day of month)
  - Time: `06:00` (Pacific Time)

---

## Setup Method 2: gcloud CLI

For automated deployment or IaC (Infrastructure as Code) workflows:

### Prerequisites

```bash
# Install gcloud if not already installed
# https://cloud.google.com/sdk/docs/install

# Authenticate
gcloud auth login

# Set project
gcloud config set project home-assistant-e8d2b
```

### Create Weekly Scheduled Query

```bash
bq mk --transfer_config \
  --project_id=home-assistant-e8d2b \
  --data_source=scheduled_query \
  --display_name="Weekly Home Summary Refresh" \
  --target_dataset=ha_data \
  --schedule="every monday 06:00" \
  --location=US \
  --params='{"query":"$(cat weekly_summary_refresh.sql)","destination_table_name_template":"weekly_home_summary","write_disposition":"WRITE_APPEND"}'
```

### Create Monthly Scheduled Query

```bash
bq mk --transfer_config \
  --project_id=home-assistant-e8d2b \
  --data_source=scheduled_query \
  --display_name="Monthly Home Summary Refresh" \
  --target_dataset=ha_data \
  --schedule="1 of month 06:00" \
  --location=US \
  --params='{"query":"$(cat monthly_summary_refresh.sql)","destination_table_name_template":"monthly_home_summary","write_disposition":"WRITE_APPEND"}'
```

### Verify Scheduled Queries

```bash
# List all scheduled queries
bq ls --transfer_config --project_id=home-assistant-e8d2b --location=US

# Get details of a specific query
bq show --transfer_config <TRANSFER_CONFIG_ID>
```

---

## Testing Before Enabling

**⚠️ Important:** Test queries manually before scheduling to ensure they work correctly.

### Test Weekly Query

```bash
# From scripts/scheduled_queries directory
bq query --use_legacy_sql=false < weekly_summary_refresh.sql
```

### Test Monthly Query

```bash
bq query --use_legacy_sql=false < monthly_summary_refresh.sql
```

**Expected Results:**
- No errors
- 1 row inserted into summary table
- Verify data in BigQuery console

---

## Monitoring

### Check Execution History

1. Go to **Scheduled queries** in BigQuery Console
2. Click on query name (e.g., "Weekly Home Summary Refresh")
3. View **"Execution history"** tab
4. Check for:
   - ✅ Success status
   - Runtime duration (~30-90 seconds)
   - Bytes processed
   - Any error messages

### Email Notifications

Enable email notifications for:
- ❌ Query failures
- ⏰ Execution delays

**Configure:**
1. Open scheduled query settings
2. Enable **"Email notifications"**
3. Add your email address

### Manual Trigger

To manually run a scheduled query (for testing or catch-up):

1. Go to scheduled query details
2. Click **"Run now"** button
3. Monitor execution in real-time

---

## Troubleshooting

### Common Issues

#### 1. Query Timeout
**Symptom:** Query fails with timeout error
**Solution:** Increase timeout in query settings (max 10 minutes)

#### 2. Insufficient Permissions
**Symptom:** `Permission denied` error
**Solution:** Grant BigQuery Job User and Data Editor roles:

```bash
gcloud projects add-iam-policy-binding home-assistant-e8d2b \
  --member="serviceAccount:YOUR_SERVICE_ACCOUNT@PROJECT.iam.gserviceaccount.com" \
  --role="roles/bigquery.jobUser"

gcloud projects add-iam-policy-binding home-assistant-e8d2b \
  --member="serviceAccount:YOUR_SERVICE_ACCOUNT@PROJECT.iam.gserviceaccount.com" \
  --role="roles/bigquery.dataEditor"
```

#### 3. No Data in Summary Tables
**Symptom:** Query runs but inserts 0 rows
**Solution:** Check:
- `sensor_data_enriched` has data for the period
- `daily_device_costs_summary` has data (90-day window)
- Date range logic in query matches current date

#### 4. Duplicate Data
**Symptom:** Multiple rows for same week/month
**Solution:** Queries include `DELETE` statement to avoid duplicates. Verify it's working:

```sql
SELECT week_start_date, COUNT(*) as row_count
FROM `home-assistant-e8d2b.ha_data.weekly_home_summary`
GROUP BY week_start_date
HAVING COUNT(*) > 1;
```

If duplicates exist, manually clean up:

```sql
-- Keep only the most recent row for each week
DELETE FROM `home-assistant-e8d2b.ha_data.weekly_home_summary`
WHERE created_at NOT IN (
  SELECT MAX(created_at)
  FROM `home-assistant-e8d2b.ha_data.weekly_home_summary`
  GROUP BY week_start_date
);
```

---

## Maintenance

### Update Holidays List

The queries include a hardcoded 2025 holidays list. Update annually:

1. Edit both SQL files
2. Add/update `holidays` CTE with new year's federal holidays
3. Re-save scheduled queries with updated SQL

**Example for 2026:**

```sql
holidays AS (
  SELECT holiday_date FROM (
    SELECT DATE('2026-01-01') as holiday_date UNION ALL
    SELECT DATE('2026-01-19') UNION ALL  -- MLK Day
    SELECT DATE('2026-02-16') UNION ALL  -- Presidents Day
    -- ... etc
  )
)
```

### Backfill Historical Data

If you need to regenerate historical summaries:

1. Delete existing data:
```sql
DELETE FROM `home-assistant-e8d2b.ha_data.weekly_home_summary`
WHERE week_start_date >= '2025-01-01';
```

2. Run backfill script (created separately)
3. Verify data integrity

---

## Query Modification

### Adding New Metrics

To add a new metric to summary tables:

1. **Update table schema:**
```sql
ALTER TABLE `home-assistant-e8d2b.ha_data.weekly_home_summary`
ADD COLUMN new_metric_name FLOAT64;
```

2. **Update scheduled query SQL:**
   - Add metric to INSERT column list
   - Add calculation in SELECT clause

3. **Re-save scheduled query** in BigQuery console

4. **Backfill historical data** if needed

### Changing Schedule

1. Go to scheduled query settings
2. Update schedule expression:
   - Weekly: `every monday HH:MM`
   - Daily: `every day HH:MM`
   - Custom: Use cron format

---

## Cost Optimization

Current estimated costs: **$0.36/month**

**Breakdown:**
- Weekly query: 8 scans/month × $0.01 = $0.08/month
- Monthly query: 1 scan/month × $0.02 = $0.02/month
- Storage: 2 tables × 50 KB each = negligible (<$0.01)

**Optimization tips:**
1. Use partitioned tables (already implemented)
2. Cluster by frequently filtered columns (already done)
3. Limit backfill to necessary date ranges only
4. Monitor query slot usage in BigQuery console

---

## Next Steps

After setting up scheduled queries:

1. ✅ Enable both queries
2. ✅ Test manual run to verify
3. ✅ Set up email notifications
4. 🚀 Build AI insights Cloud Function (next phase)
5. 📧 Configure weekly report email delivery

---

## Support

**Documentation:**
- [BigQuery Scheduled Queries](https://cloud.google.com/bigquery/docs/scheduling-queries)
- [Transfer Service API](https://cloud.google.com/bigquery-transfer/docs/reference/rest)

**Project Files:**
- Architecture: `/WEEKLY_MONTHLY_REPORTING_ARCHITECTURE.md`
- Table schemas: See CREATE TABLE statements in backfill queries
- AI insights design: Coming in Phase 3
